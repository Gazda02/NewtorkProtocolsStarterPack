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


def default_bind_host() -> str:
    return "0.0.0.0"


def default_connect_host() -> str:
    return "127.0.0.1"


def udp_recv(sock: socket.socket, buf_size: int = BUF_SIZE) -> tuple[bytes, tuple[str, int]]:
    data, addr = sock.recvfrom(buf_size)
    return data, addr


def _checksum_ones_complement(data: bytes) -> int:
    if len(data) % 2 == 1:
        data += b"\x00"

    s = 0
    for i in range(0, len(data), 2):
        s += (data[i] << 8) + data[i + 1]
        s = (s & 0xFFFF) + (s >> 16)

    return (~s) & 0xFFFF


def raw_udp_send(
    *,
    src_ip: str,
    dst_ip: str,
    src_port: int,
    dst_port: int,
    payload: bytes,
    ttl: int = 64,
    identification: int = 0,
) -> None:
    if len(payload) > 60_000:
        raise ValueError("Payload too large (avoid fragmentation)")

    src_ip_bytes = socket.inet_aton(src_ip)
    dst_ip_bytes = socket.inet_aton(dst_ip)

    # --- UDP ---
    udp_len = 8 + len(payload)
    udp_checksum = 0
    udp_header = struct.pack("!HHHH", src_port, dst_port, udp_len, udp_checksum)

    pseudo = struct.pack("!4s4sBBH", src_ip_bytes, dst_ip_bytes, 0, socket.IPPROTO_UDP, udp_len)
    udp_checksum = _checksum_ones_complement(pseudo + udp_header + payload)

    # 0 checksum in IPv4 UDP means "checksum disabled"; we still set computed value
    udp_header = struct.pack("!HHHH", src_port, dst_port, udp_len, udp_checksum)

    # --- IPv4 ---
    version = 4
    ihl = 5  # 20 bytes
    ver_ihl = (version << 4) | ihl
    tos = 0
    total_len = 20 + udp_len
    flags_frag = 0
    ttl = ttl
    proto = socket.IPPROTO_UDP
    hdr_checksum = 0

    ip_header = struct.pack(
        "!BBHHHBBH4s4s",
        ver_ihl,
        tos,
        total_len,
        identification,
        flags_frag,
        ttl,
        proto,
        hdr_checksum,
        src_ip_bytes,
        dst_ip_bytes,
    )
    hdr_checksum = _checksum_ones_complement(ip_header)

    ip_header = struct.pack(
        "!BBHHHBBH4s4s",
        ver_ihl,
        tos,
        total_len,
        identification,
        flags_frag,
        ttl,
        proto,
        hdr_checksum,
        src_ip_bytes,
        dst_ip_bytes,
    )

    packet = ip_header + udp_header + payload

    # Send with IP_HDRINCL (we include our own IPv4 header)
    with socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_RAW) as s:
        s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
        s.sendto(packet, (dst_ip, dst_port))