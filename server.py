import argparse
import logging
import socket

from protocols import (
    setup_logging,
    default_bind_host,
    udp_recv,
    DEFAULT_TIMEOUT_S,
)


def make_udp_server_socket(host: str, port: int, timeout_s: float = DEFAULT_TIMEOUT_S) -> socket.socket:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout_s)
    s.bind((host, port))
    return s


def run_udp_server(host: str, port: int) -> None:
    with make_udp_server_socket(host, port) as s:
        logging.info("UDP server listening on %s:%d", host, port)

        while True:
            try:
                data, addr = udp_recv(s)
            except socket.timeout:
                logging.debug("recvfrom() timeout (3s) - still listening")
                continue

            logging.info("UDP RX from %s: %r", addr, data)


def parse_args():
    ap = argparse.ArgumentParser(description="Server: UDP over IPv4")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("-v", "--verbose", action="store_true")
    return ap.parse_args()


def main():
    args = parse_args()
    setup_logging(args.verbose)

    if args.host is None:
        args.host = default_bind_host()

    run_udp_server(args.host, args.port)


if __name__ == "__main__":
    '''python3 server.py --port 9000 -v'''
    main()