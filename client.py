import argparse
import logging
import socket

from protocols import (
    setup_logging,
    default_connect_host,
    raw_udp_send,
)


def run_udp_client_raw(src_ip: str, src_port: int, dst_ip: str, dst_port: int, message: str) -> None:
    payload = message.encode("utf-8")
    logging.info("RAW UDP TX %s:%d -> %s:%d payload=%r", src_ip, src_port, dst_ip, dst_port, payload)

    # RAW requires root or CAP_NET_RAW
    raw_udp_send(
        src_ip=src_ip,
        dst_ip=dst_ip,
        src_port=src_port,
        dst_port=dst_port,
        payload=payload,
    )
    logging.info("RAW UDP sent")


def parse_args():
    ap = argparse.ArgumentParser(description="Client: UDP over IPv4 on raw socket")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--message", default="hello")
    ap.add_argument("--src-ip", default=None, help="Source IPv4 for RAW UDP")
    ap.add_argument("--src-port", type=int, default=55555, help="Source port for RAW UDP")
    ap.add_argument("-v", "--verbose", action="store_true")
    return ap.parse_args()


def main():
    args = parse_args()
    setup_logging(args.verbose)

    if args.host is None:
        args.host = default_connect_host()

    if args.src_ip is None:
        raise SystemExit("--src-ip is required when using --raw")

    run_udp_client_raw(args.src_ip, args.src_port, args.host, args.port, args.message)



if __name__ == "__main__":
    '''sudo python3 client.py --src-ip 127.0.0.1 --src-port 55555 --host 127.0.0.1 --port 9000 --message "RAW UDP test" -v'''
    main()