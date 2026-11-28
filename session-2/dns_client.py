"""DNS client supporting UDP and TCP socket queries."""

from __future__ import annotations
import argparse
import json
import socket
import time
from dns_protocol import (BUFFER_SIZE, DEFAULT_HOST, DEFAULT_PORT, SUPPORTED_RECORD_TYPES,
                         build_query, decode_response, encode_message, recv_line)


class DNSClient:
    def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT, protocol="udp", timeout=5.0):
        if protocol not in ("udp", "tcp"):
            raise ValueError("Protocol must be udp or tcp.")
        self.host, self.port, self.protocol, self.timeout = host, port, protocol, timeout

    def query(self, domain, record_type="A", protocol=None):
        proto = protocol or self.protocol
        payload = encode_message(build_query(domain, record_type))
        start = time.perf_counter()
        if proto == "udp":
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(self.timeout)
                sock.sendto(payload, (self.host, self.port))
                raw, _ = sock.recvfrom(BUFFER_SIZE)
        elif proto == "tcp":
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(self.timeout)
                sock.connect((self.host, self.port))
                sock.sendall(payload)
                raw = recv_line(sock)
        else:
            raise ValueError("Protocol must be udp or tcp.")
        return decode_response(raw), (time.perf_counter() - start) * 1000


def format_response(response, elapsed_ms=None):
    lines = [f"Domain      : {response.get('domain', '')}",
             f"Record Type : {response.get('record_type', '')}",
             f"Status      : {response.get('status', '')}",
             f"Source      : {response.get('source', 'NONE')}",
             f"TTL         : {response.get('ttl', 0)}s"]
    if elapsed_ms is not None:
        lines.append(f"Latency     : {elapsed_ms:.2f} ms")
    if response.get("cname_chain"):
        lines.append("CNAME Chain : " + " -> ".join(response["cname_chain"]))
    records = response.get("records")
    if records:
        lines.append("Records     :")
        for kind, values in records.items():
            lines.append(f"  {kind:<5} -> {', '.join(values)}")
    else:
        lines.append("Resolved IP : " + (", ".join(response.get("answers", [])) or "(none)"))
    if response.get("error"):
        lines.append("Error       : " + response["error"])
    return "\n".join(lines)


def run_interactive(client):
    print(f"DNS Client targeting {client.host}:{client.port}. Ensure the server is running.")
    while True:
        try:
            line = input(f"dns[{client.protocol}]> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        if line.lower() in (":quit", "quit", "exit", ":q"):
            return 0
        if line.lower().startswith(":protocol "):
            proto = line.split(maxsplit=1)[1].lower()
            if proto in ("udp", "tcp"):
                client.protocol = proto
            else:
                print("Use :protocol udp or :protocol tcp")
            continue
        if line.lower() in (":help", "help", "?"):
            print("Enter a domain, optionally followed by A, AAAA, CNAME, or ANY. Commands: :protocol udp/tcp, :quit")
            continue
        parts = line.split()
        try:
            response, elapsed = client.query(parts[0], parts[1].upper() if len(parts) > 1 else "A")
            print(format_response(response, elapsed), "\n")
        except (OSError, ValueError) as exc:
            print("Error:", exc)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Query the DNS socket server.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--protocol", choices=("udp", "tcp"), default="udp")
    parser.add_argument("--domain")
    parser.add_argument("--type", dest="record_type", choices=SUPPORTED_RECORD_TYPES, default="A")
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    client = DNSClient(args.host, args.port, args.protocol, args.timeout)
    if not args.domain:
        return run_interactive(client)
    try:
        response, elapsed = client.query(args.domain, args.record_type)
    except (OSError, ValueError) as exc:
        print("Error:", exc)
        return 1
    print(json.dumps(response, indent=2) if args.json else format_response(response, elapsed))
    return 0 if response.get("status") == "NOERROR" else 2


if __name__ == "__main__":
    raise SystemExit(main())
