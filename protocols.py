import logging
import socket
import struct
from typing import Union


DEFAULT_TIMEOUT_S = 3.0
BUF_SIZE = 65535


TCP_LEN_FMT = "!I"
TCP_LEN_SIZE = struct.calcsize(TCP_LEN_FMT)
TCP_MAX_FRAME = 10_000_000  # zabezpieczenie (10 MB)

Addr = Union[tuple[str, int], tuple[str, int, int, int]]  # (host,port) lub pełny IPv6 tuple


def setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(message)s",
    )


def get_af(ipv6: bool) -> int:
    return socket.AF_INET6 if ipv6 else socket.AF_INET


def default_bind_host(ipv6: bool) -> str:
    return "::" if ipv6 else "0.0.0.0"


def default_connect_host(ipv6: bool) -> str:
    return "::1" if ipv6 else "127.0.0.1"


def recv_exact(sock: socket.socket, n: int) -> bytes:
    chunks = []
    remaining = n
    while remaining > 0:
        part = sock.recv(remaining)
        if not part:
            raise ConnectionError("Connection closed while receiving")
        chunks.append(part)
        remaining -= len(part)
    return b"".join(chunks)


def tcp_send(sock: socket.socket, payload: bytes) -> None:
    if len(payload) > TCP_MAX_FRAME:
        raise ValueError(f"Frame too large: {len(payload)} > {TCP_MAX_FRAME}")
    header = struct.pack(TCP_LEN_FMT, len(payload))
    sock.sendall(header + payload)


def tcp_recv(sock: socket.socket) -> bytes:
    raw_len = recv_exact(sock, TCP_LEN_SIZE)
    (n,) = struct.unpack(TCP_LEN_FMT, raw_len)

    if n > TCP_MAX_FRAME:
        raise ValueError(f"Unreasonable frame length: {n}")

    return recv_exact(sock, n)


def udp_send(sock: socket.socket, addr: tuple[str, int], data: bytes) -> None:
    sock.sendto(data, addr)


def udp_recv(sock: socket.socket, buf_size: int = BUF_SIZE) -> tuple[bytes, tuple[str, int]]:
    data, addr = sock.recvfrom(buf_size)
    return data, addr