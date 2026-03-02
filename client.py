import argparse
import logging
import socket

from protocols import (
    setup_logging,
    get_af,
    default_connect_host,
    tcp_recv,
    tcp_send,
    udp_recv,
    udp_send,
    DEFAULT_TIMEOUT_S,
)


def make_tcp_client_socket(ipv6: bool, timeout_s: float = DEFAULT_TIMEOUT_S) -> socket.socket:
    s = socket.socket(get_af(ipv6), socket.SOCK_STREAM)
    s.settimeout(timeout_s)
    return s


def run_tcp_client(host: str, port: int, ipv6: bool, message: str) -> None:
    with make_tcp_client_socket(ipv6=ipv6) as s:
        logging.info("Connecting TCP to %s:%d (ipv6=%s)", host, port, ipv6)
        s.connect((host, port))
        logging.info("Connected")

        payload = message.encode("utf-8")
        tcp_send(s, payload)
        logging.info("TCP TX frame payload: %r", payload)

        try:
            resp = tcp_recv(s)
        except socket.timeout:
            logging.warning("TCP timeout waiting for response (3s)")
            return

        logging.info("TCP RX frame payload: %r", resp)


def make_udp_client_socket(ipv6: bool, timeout_s: float = DEFAULT_TIMEOUT_S) -> socket.socket:
    s = socket.socket(get_af(ipv6), socket.SOCK_DGRAM)
    s.settimeout(timeout_s)
    return s


def run_udp_client(host: str, port: int, ipv6: bool, message: str) -> None:
    with make_udp_client_socket(ipv6=ipv6) as s:
        server = (host, port)
        data = message.encode("utf-8")

        udp_send(s, server, data)
        logging.info("UDP TX to %s: %r", server, data)

        try:
            resp, addr = udp_recv(s)
        except socket.timeout:
            logging.warning("UDP timeout waiting for response (3s)")
            return

        logging.info("UDP RX from %s: %r", addr, resp)


def parse_args():
    ap = argparse.ArgumentParser(description="Client: TCP/UDP over IPv4/IPv6 (TCP has framing)")
    ap.add_argument("--mode", choices=["tcp", "udp"], required=True)
    ap.add_argument("--ipv6", action="store_true", help="Use IPv6 (AF_INET6)")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--message", default="hello")
    ap.add_argument("-v", "--verbose", action="store_true")
    return ap.parse_args()


def main():
    args = parse_args()
    setup_logging(args.verbose)

    if args.host is None:
        args.host = default_connect_host(args.ipv6)

    if args.mode == "tcp":
        run_tcp_client(args.host, args.port, args.ipv6, args.message)
    else:
        run_udp_client(args.host, args.port, args.ipv6, args.message)


if __name__ == "__main__":
    main()