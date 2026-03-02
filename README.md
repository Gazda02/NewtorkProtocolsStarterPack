<!--# Starter pack: TCP/UDP (IPv4/IPv6) + RAW (sniffing) + permissions + firewall -->
# Starter pack: TCP/UDP (IPv4/IPv6) + permissions + firewall


## Introduction
This project is a small “starter pack” for network communication programming without using ready-made frameworks (HTTP etc.). It implements:

- **Layer 4 (transport)**: TCP and UDP (client + server)
- **IPv4 and IPv6**: selected using the optional `--ipv6` parameter
- **TCP framing**: custom framing of messages in TCP (`4 bytes length + payload`) to restore message boundaries in the TCP byte stream
<!-- **Layer 3 (IP) – RAW sockets**: sniffing ICMP packets for IPv4 and parsing headers (IPv4 + ICMP) -->
- Instructions for:
  - <!--running RAW and--> ports `<1024` **without root** (Linux capabilities)
  - firewall tests (UFW)

> [!NOTE]
> Tested environments: **Linux** and **WSL2**

> [!IMPORTANT]
> Firewall is best demonstrated on Linux
---

## Files
- `protocols.py` – shared functions (TCP/UDP sockets, IPv4/IPv6)
- `server.py` – TCP/UDP server
- `client.py` – TCP/UDP client
<!-- `raw_sniffer_ipv4_icmp.py` – RAW ICMP sniffer (IPv4), parses IPv4 + ICMP headers -->

---

## Requirements
- Python 3.10+ (should also work on 3.8+, but newer is recommended)
- Linux or WSL2
- For RAW: `root` or capability `CAP_NET_RAW` is required
- For ports `<1024`: `root` or capability `CAP_NET_BIND_SERVICE` is required

> [!IMPORTANT]
> The program was written and tested on Ubuntu distro.
---

## Quick start (IPv4)

### TCP
Terminal 1 (server):
```bash
python3 server.py --mode tcp --port 9000 -v
```

Terminal 2 (client):
```bash
python3 client.py --mode tcp --port 9000 --message "hello world!" -v
```

### UDP
Terminal 1 (server):
```bash
python3 server.py --mode udp --port 9001 -v
```

Terminal 2 (client):
```bash
python3 client.py --mode udp --port 9001 --message "hello world!" -v
```

---

## IPv6

### TCP IPv6 (loopback)
Terminal 1:
```bash
python3 server.py --mode tcp --ipv6 --port 9000 -v
```

Terminal 2:
```bash
python3 client.py --mode tcp --ipv6 --port 9000 --message "hello world! IPv6" -v
```

### UDP IPv6 (loopback)
Terminal 1:
```bash
python3 server.py --mode udp --ipv6 --port 9001 -v
```

Terminal 2:
```bash
python3 client.py --mode udp --ipv6 --port 9001 --message "hello world! IPv6" -v
```

---

## Help / command list (CLI)

### Most important options:
- `--mode {tcp,udp}` – protocol selection
- `--host HOST` – bind address (defaults: `0.0.0.0`/`::` for server and `127.0.0.1`/`::1` for client)
- `--port PORT` – listening port
- `--ipv6` – use IPv6
- `-v/--verbose` – DEBUG logs
- `--message TEXT` – client only

<!--### RAW sniffer (IPv4 ICMP)
```bash
python3 raw_sniffer_ipv4_icmp.py -h
```

Options:
- `--count N` – number of packets to capture
- `-v/--verbose`

---

## RAW sockets – run and test

### Run (initially as root)
In one terminal:
```bash
sudo python3 raw_sniffer_ipv4_icmp.py --count 5 -v
```

In another terminal, generate ICMP (ping), e.g.:
```bash
ping -c 5 8.8.8.8
```
or locally:
```bash
ping -c 5 127.0.0.1
```

The sniffer should print entries with IPv4 fields (src/dst/ttl/proto) and ICMP (type/code and echo id/seq for ping).

--->

## Running without root – without giving capabilities to the system Python

> [!WARNING]
> The method below grants capabilities **only to the interpreter inside the venv**, so you do not modify `/usr/bin/python3`.
> It is not recommended to grant the permissions below to the system interpreter.

### 1) Create a venv
In the project directory:
```bash
python3 -m venv venv
source venv/bin/activate
which python
```

Expected `which python` output:
- `.../your_project/venv/bin/python`

### 2) Grant capabilities to the venv interpreter

<!--#### RAW sockets (CAP_NET_RAW)
```bash
sudo setcap cap_net_raw+ep $(readlink -f $(which python))
getcap $(readlink -f $(which python))
```

After this, the RAW sniffer should work as a regular user:
```bash
python raw_sniffer_ipv4_icmp.py --count 5 -v
```-->

#### Ports <1024 (CAP_NET_BIND_SERVICE)
```bash
sudo setcap cap_net_bind_service+ep $(readlink -f $(which python))
getcap $(readlink -f $(which python))
```

After this, the server can bind to a port <1024 without `sudo`, e.g. TCP on port 80:
```bash
python server.py --proto tcp --port 80 -v
```

### 3) Remove capabilities (cleanup)
```bash
sudo setcap -r $(readlink -f venv/bin/python)
getcap $(readlink -f venv/bin/python)
```

---

## Firewall – example test case (UFW, Linux)

Scenario:
- block TCP on port `9000` and allow TCP on port `9002`
- block UDP on port `9001` and allow UDP on port `9003`

### 0) Start: enable UFW and check status
```bash
sudo ufw enable
sudo ufw status verbose
```

### 1) Set rules
```bash
sudo ufw deny 9000/tcp
sudo ufw allow 9002/tcp

sudo ufw deny 9001/udp
sudo ufw allow 9003/udp

sudo ufw status numbered
```

### 2) TCP test – blocked port (9000)
Start the server:
```bash
python3 server.py --mode tcp --port 9000 -v
```

Try the client:
```bash
python3 client.py --mdoe tcp --host 127.0.0.1 --port 9000 --message "firewall test" -v
```

Expected result: no connection / timeout / refused (depending on the system and rules).

### 3) TCP test – allowed port (9002)
Server:
```bash
python3 server.py --proto tcp --port 9002 -v
```

Client:
```bash
python3 client.py --proto tcp --host 127.0.0.1 --port 9002 --message "test" -v
```

Expected result: client receives `OK(TCP): ...`.

### 4) UDP test – blocked port (9001)
Server:
```bash
python3 server.py --proto udp --port 9001 -v
```

Client:
```bash
python3 client.py --proto udp --host 127.0.0.1 --port 9001 --message "test" -v
```

Expected result: the client sends, but **does not receive a response** (timeout after 3s).

### 5) UDP test – allowed port (9003)
Server:
```bash
python3 server.py --proto udp --port 9003 -v
```

Client:
```bash
python3 client.py --proto udp --host 127.0.0.1 --port 9003 --message "test" -v
```

Expected result: client receives `OK(UDP): ...`.

### 6) Cleanup rules (optional)
Remove rules using the “numbered” list:
```bash
sudo ufw status numbered
sudo ufw delete <NUMBER>
```

---

## Practical notes
> [!NOTE]
> Socket timeouts are set to **3 seconds**, so when the firewall blocks traffic the client usually ends with a timeout message.

> [!TIP]
> On WSL2 the firewall can behave differently than on a classic Linux installation — for demonstration it is best to use Linux.

> [!IMPORTANT]
> The program was written and tested on Ubuntu