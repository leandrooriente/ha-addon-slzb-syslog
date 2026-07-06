# SLZB Syslog Receiver (Home Assistant add-on)

A tiny UDP syslog (RFC 3164) receiver that captures SMLight **SLZB-OS** device
logs on Home Assistant OS. Useful for diagnosing Zigbee coordinator reboots /
socket drops when lights become unresponsive.

It listens on UDP (default **5140** — a high port so HAOS doesn't need elevated
privileges), writes every received line with a timestamp + source IP to
`/share/slzb-syslog/slzb.log`, and also echoes lines to the add-on log for a
live view. Rotates at `max_size_mb`, keeping `keep` files.

## Install

1. In Home Assistant: **Settings → Add-ons → Add-on store → ⋮ → Repositories**
2. Add: `https://github.com/leandrooriente/ha-addon-slzb-syslog`
3. Find **SLZB Syslog Receiver** → Install → turn on **Start on boot**.
4. (Optional) Under *Configuration*, change `port` if you like. Start the add-on.

## Point SLZB-OS at it

In the SLZB-OS web UI → **Syslog settings**:

- Enable syslog ✅
- Server IP: `<your Home Assistant IP>`
- Server port: `5140` (must match the add-on's `port`)

## Read the logs

- **Live view:** add-on → **Log** tab.
- **Persistent file:** `/share/slzb-syslog/slzb.log` (and `.1`, `.2` …) — read it
  via the **Samba** add-on (the `share` folder) or over SSH (`cat /share/slzb-syslog/slzb.log`).

## Options

| Option        | Default | Description                                  |
|---------------|---------|----------------------------------------------|
| `port`        | 5140    | UDP port to listen on (match SLZB setting)   |
| `max_size_mb` | 10      | Rotate the log once it exceeds this size      |
| `keep`        | 5       | Number of rotated files to keep               |

No secrets, keys, or passwords are handled by this add-on; it only receives UDP
text and writes it to a local file.
