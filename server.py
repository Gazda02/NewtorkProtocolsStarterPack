import argparse
import logging
import socket

from protocols import (
    setup_logging,
    default_bind_host,
    tcp_recv,
    tcp_send,
    udp_recv,
    udp_send,
    DEFAULT_TIMEOUT_S,
)


def make_tcp_server_socket(host: str, port: int, timeout_s: float = DEFAULT_TIMEOUT_S) -> socket.socket:
    s = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.settimeout(timeout_s)
    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)

    s.bind((host, port))
    s.listen(10)
    return s


def run_tcp_server(host: str, port: int) -> None:
    with make_tcp_server_socket(host, port) as s:
        logging.info("TCP server listening on %s:%d", host, port)

        while True:
            try:
                conn, addr = s.accept()
            except socket.timeout:
                logging.debug("accept() timeout (3s) - still listening")
                continue

            logging.info("TCP client connected: %s", addr)
            conn.settimeout(3.0)

            with conn:
                while True:
                    try:
                        payload = tcp_recv(conn)
                    except socket.timeout:
                        logging.debug("tcp_recv() timeout from %s", addr)
                        continue
                    except ConnectionError:
                        logging.info("TCP client disconnected: %s", addr)
                        break
                    except Exception as e:
                        logging.warning("TCP protocol error from %s: %s", addr, e)
                        break

                    logging.info("TCP RX frame from %s: %r", addr, payload)

                    resp = b"OK(TCP): " + payload
                    tcp_send(conn, resp)
                    logging.info("TCP TX frame to %s: %r", addr, resp)


def make_udp_server_socket(host: str, port: int, timeout_s: float = DEFAULT_TIMEOUT_S) -> socket.socket:
    s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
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
            resp = b"OK(UDP): " + data
            udp_send(s, addr, resp)
            logging.info("UDP TX to %s: %r", addr, resp)


def parse_args():
    ap = argparse.ArgumentParser(description="Server: TCP/UDP over IPv6 (TCP has framing)")
    ap.add_argument("--mode", choices=["tcp", "udp"], required=True)
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("-v", "--verbose", action="store_true")
    return ap.parse_args()


def main():
    args = parse_args()
    setup_logging(args.verbose)

    if args.host is None:
        args.host = default_bind_host()

    if args.mode == "tcp":
        run_tcp_server(args.host, args.port)
    else:
        run_udp_server(args.host, args.port)


if __name__ == "__main__":
    '''
    python3 server.py --mode tcp --port 9000 -v
    python3 server.py --mode udp --port 9000 -v
    '''
    main()