#!/usr/bin/env python3
"""Minimal UDP syslog (RFC 3164) receiver for SLZB-OS device logs.

Listens on a UDP port, writes each datagram (with a receive timestamp and
source IP) to a persistent file in /share, and also echoes to stdout so the
lines appear live in the Home Assistant add-on log. A 60s heartbeat makes it
obvious the process is alive even when traffic is quiet.
"""
import datetime
import json
import os
import signal
import socket
import sys
import threading
import time

OPTIONS_FILE = "/data/options.json"


def load_options():
    try:
        with open(OPTIONS_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


opts = load_options()
PORT = int(opts.get("port", 5140))
MAX_BYTES = int(opts.get("max_size_mb", 10)) * 1024 * 1024
KEEP = int(opts.get("keep", 5))

LOG_DIR = "/share/slzb-syslog"
LOG_FILE = os.path.join(LOG_DIR, "slzb.log")
os.makedirs(LOG_DIR, exist_ok=True)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(("0.0.0.0", PORT))
print(f"SLZB syslog receiver: listening on UDP/{PORT}, writing to {LOG_FILE}", flush=True)

packet_count = 0


def heartbeat():
    while True:
        time.sleep(60)
        print(f"SLZB syslog receiver: alive, packets received: {packet_count}", flush=True)


threading.Thread(target=heartbeat, daemon=True).start()


def rotate():
    for i in range(KEEP - 1, 0, -1):
        src = f"{LOG_FILE}.{i}"
        dst = f"{LOG_FILE}.{i + 1}"
        if os.path.exists(src):
            os.replace(src, dst)
    if os.path.exists(LOG_FILE):
        os.replace(LOG_FILE, f"{LOG_FILE}.1")


def stop(signum, frame):
    print("SLZB syslog receiver: stopping", flush=True)
    sys.exit(0)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)

while True:
    try:
        data, addr = sock.recvfrom(8192)
        packet_count += 1
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = data.decode("utf-8", errors="replace").rstrip("\n")
        msg = f"{ts} {addr[0]} {line}\n"
        with open(LOG_FILE, "a") as f:
            f.write(msg)
        sys.stdout.write(msg)
        sys.stdout.flush()
        if os.path.getsize(LOG_FILE) > MAX_BYTES:
            rotate()
    except SystemExit:
        raise
    except Exception as e:
        print(f"SLZB syslog receiver: error: {e}", flush=True)
