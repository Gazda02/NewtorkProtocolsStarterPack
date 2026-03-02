import logging
import socket


DEFAULT_TIMEOUT_S = 3.0
BUF_SIZE = 65535


def setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(message)s",
    )


def tcp_send(sock: socket.socket, data: bytes) -> None:
    sock.sendall(data)


def tcp_recv(sock: socket.socket, max_bytes: int = 4096) -> bytes:
    return sock.recv(max_bytes)


def udp_send(sock: socket.socket, addr: tuple[str, int], data: bytes) -> None:
    sock.sendto(data, addr)


def udp_recv(sock: socket.socket, buf_size: int = BUF_SIZE) -> tuple[bytes, tuple[str, int]]:
    data, addr = sock.recvfrom(buf_size)
    return data, addr