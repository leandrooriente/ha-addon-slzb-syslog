FROM alpine:3.20
RUN apk add --no-cache python3
COPY slzb_syslog.py /slzb_syslog.py
CMD ["python3", "/slzb_syslog.py"]
