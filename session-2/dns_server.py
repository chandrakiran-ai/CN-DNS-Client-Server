"""Multi-protocol (UDP & TCP) DNS-based socket server."""

from __future__ import annotations

import argparse
import json
import math
import socket
import threading
import time
from pathlib import Path
from typing import Any

from dns_protocol import (
    BUFFER_SIZE, DEFAULT_HOST, DEFAULT_PORT, STATUS_FORMERR, STATUS_NOERROR,
    STATUS_NOTIMP, STATUS_NXDOMAIN, STATUS_SERVFAIL, SUPPORTED_RECORD_TYPES,
    build_response, decode_request, encode_message, is_valid_domain,
    normalize_domain, recv_line,
)

DEFAULT_RECORDS_PATH = Path(__file__).with_name("dns_records.json")


class TTLCache:
    """Thread-safe in-memory DNS response cache with per-entry TTL expiration."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._entries: dict[tuple[str, str], tuple[list[str], dict[str, list[str]] | None, list[str], float, str]] = {}
        self.hits = 0
        self.misses = 0

    def get(self, domain: str, record_type: str):
        key = (domain, record_type)
        now = time.monotonic()
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                self.misses += 1
                return None
            answers, records, chain, expires, source = entry
            remaining = expires - now
            if remaining <= 0:
                del self._entries[key]
                self.misses += 1
                return None
            self.hits += 1
            return (list(answers), {k: list(v) for k, v in records.items()} if records is not None else None,
                    list(chain), max(1, int(math.ceil(remaining))), source)

    def set(self, domain, record_type, answers, records, chain, ttl, source):
        if ttl <= 0:
            return
        with self._lock:
            self._entries[(domain, record_type)] = (
                list(answers), {k: list(v) for k, v in records.items()} if records is not None else None,
                list(chain), time.monotonic() + ttl, source
            )


class DNSResolver:
    """Resolve names from a local zone, cache, or optional OS DNS resolver."""

    def __init__(self, records_path=DEFAULT_RECORDS_PATH, records=None, allow_upstream=True,
                 default_ttl=60, max_cname_depth=8):
        self.allow_upstream = allow_upstream
        self.default_ttl = default_ttl
        self.max_cname_depth = max_cname_depth
        self.cache = TTLCache()
        self.zone = {}
        if records is not None:
            self._load_zone_dict(records)
        elif records_path is not None:
            self.load_records(records_path)

    def load_records(self, records_path):
        path = Path(records_path)
        if not path.exists():
            self.zone = {}
            return
        with path.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict):
            raise ValueError("DNS zone file must contain a JSON object.")
        self._load_zone_dict(data)

    def _load_zone_dict(self, data):
        self.zone = {normalize_domain(k): dict(v) for k, v in data.items()}

    def resolve(self, domain, record_type="A", query_id=None):
        name = normalize_domain(domain)
        kind = record_type.strip().upper()
        if not is_valid_domain(name):
            return build_response(query_id=query_id, domain=name, record_type=kind,
                                  status=STATUS_FORMERR, error=f"Invalid domain name: '{domain}'.")
        if kind not in SUPPORTED_RECORD_TYPES:
            return build_response(query_id=query_id, domain=name, record_type=kind,
                                  status=STATUS_NOTIMP, error=f"Unsupported record type '{kind}'.")
        cached = self.cache.get(name, kind)
        if cached:
            answers, records, chain, ttl, _ = cached
            return build_response(query_id=query_id, domain=name, record_type=kind,
                                  status=STATUS_NOERROR, answers=answers, records=records,
                                  cname_chain=chain, ttl=ttl, source="CACHE")

        current, visited, chain = name, {name}, []
        min_ttl = None
        while current in self.zone:
            entry = self.zone[current]
            ttl = int(entry.get("ttl", self.default_ttl))
            min_ttl = ttl if min_ttl is None else min(min_ttl, ttl)
            target = entry.get("CNAME")
            if kind == "CNAME":
                answers = [normalize_domain(str(target))] if target else []
                return build_response(query_id=query_id, domain=name, record_type=kind,
                                      status=STATUS_NOERROR, answers=answers, ttl=ttl, source="LOCAL")
            if target and kind not in entry:
                target = normalize_domain(str(target))
                if target in visited or len(chain) >= self.max_cname_depth:
                    return build_response(query_id=query_id, domain=name, record_type=kind,
                                          status=STATUS_SERVFAIL, cname_chain=chain,
                                          error="CNAME resolution loop or max depth exceeded.")
                visited.add(target)
                chain.append(target)
                current = target
                continue
            ttl = min_ttl if min_ttl is not None else self.default_ttl
            if kind == "ANY":
                records = {}
                if chain:
                    records["CNAME"] = list(chain)
                for rtype in ("A", "AAAA"):
                    values = [str(x) for x in entry.get(rtype, [])]
                    if values:
                        records[rtype] = values
                answers = [x for rtype in ("A", "AAAA") for x in records.get(rtype, [])]
                self.cache.set(name, kind, answers, records, chain, ttl, "LOCAL")
                return build_response(query_id=query_id, domain=name, record_type=kind,
                                      status=STATUS_NOERROR, answers=answers, records=records,
                                      cname_chain=chain, ttl=ttl, source="LOCAL")
            answers = [str(x) for x in entry.get(kind, [])]
            if answers:
                self.cache.set(name, kind, answers, None, chain, ttl, "LOCAL")
            return build_response(query_id=query_id, domain=name, record_type=kind,
                                  status=STATUS_NOERROR, answers=answers, cname_chain=chain,
                                  ttl=ttl, source="LOCAL")

        if self.allow_upstream and kind != "CNAME":
            family = {"A": socket.AF_INET, "AAAA": socket.AF_INET6, "ANY": socket.AF_UNSPEC}[kind]
            try:
                infos = socket.getaddrinfo(current, None, family=family)
            except socket.gaierror:
                infos = []
            ipv4, ipv6 = [], []
            for info in infos:
                address = info[4][0]
                target_list = ipv4 if info[0] == socket.AF_INET else ipv6 if info[0] == socket.AF_INET6 else None
                if target_list is not None and address not in target_list:
                    target_list.append(address)
            records = None
            if kind == "A":
                answers = ipv4
            elif kind == "AAAA":
                answers = ipv6
            else:
                records = {k: v for k, v in (("A", ipv4), ("AAAA", ipv6)) if v}
                if chain:
                    records["CNAME"] = chain
                answers = ipv4 + ipv6
            if answers:
                self.cache.set(name, kind, answers, records, chain, self.default_ttl, "UPSTREAM")
                return build_response(query_id=query_id, domain=name, record_type=kind,
                                      status=STATUS_NOERROR, answers=answers, records=records,
                                      cname_chain=chain, ttl=self.default_ttl, source="UPSTREAM")
        return build_response(query_id=query_id, domain=name, record_type=kind,
                              status=STATUS_NXDOMAIN, cname_chain=chain,
                              error=f"Domain '{name}' not found.")


class DNSServer:
    """Socket server that can listen on UDP, TCP, or both."""

    def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT, protocol="both", resolver=None, quiet=False):
        if protocol not in ("udp", "tcp", "both"):
            raise ValueError("Protocol must be udp, tcp, or both.")
        self.host, self.port, self.protocol = host, port, protocol
        self.resolver = resolver or DNSResolver()
        self.quiet = quiet
        self.stop_event = threading.Event()
        self.sockets = []

    def log(self, message):
        if not self.quiet:
            print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)

    def start(self):
        self.stop_event.clear()
        if self.protocol in ("udp", "both"):
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind((self.host, self.port))
            self.udp = sock
            self.port = sock.getsockname()[1]
            threading.Thread(target=self.serve_udp, daemon=True).start()
        if self.protocol in ("tcp", "both"):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((self.host, self.port))
            sock.listen(32)
            self.tcp = sock
            self.port = sock.getsockname()[1]
            threading.Thread(target=self.serve_tcp, daemon=True).start()
        self.log(f"DNS server listening on {self.host}:{self.port} ({self.protocol.upper()})")

    def stop(self):
        self.stop_event.set()
        for sock in (getattr(self, "udp", None), getattr(self, "tcp", None)):
            if sock:
                sock.close()

    def process(self, raw, transport, address):
        request, error = decode_request(raw)
        if error or request is None:
            response = build_response(query_id=None, domain="", record_type="A",
                                      status=STATUS_FORMERR, error=error or "Invalid query.")
        else:
            response = self.resolver.resolve(request["domain"], request["record_type"], request["id"])
        self.log(f"{transport} {address} -> {response['status']} {response['answers']}")
        return encode_message(response)

    def serve_udp(self):
        while not self.stop_event.is_set():
            try:
                data, address = self.udp.recvfrom(BUFFER_SIZE)
                self.udp.sendto(self.process(data, "UDP", address), address)
            except OSError:
                break

    def serve_tcp(self):
        while not self.stop_event.is_set():
            try:
                conn, address = self.tcp.accept()
                threading.Thread(target=self.handle_tcp, args=(conn, address), daemon=True).start()
            except OSError:
                break

    def handle_tcp(self, conn, address):
        with conn:
            try:
                raw = recv_line(conn)
                if raw:
                    conn.sendall(self.process(raw, "TCP", address))
            except OSError:
                pass


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Run the DNS socket server.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--protocol", choices=("both", "udp", "tcp"), default="both")
    parser.add_argument("--records", default=str(DEFAULT_RECORDS_PATH))
    parser.add_argument("--no-upstream", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    server = DNSServer(args.host, args.port, args.protocol,
                       DNSResolver(args.records, allow_upstream=not args.no_upstream), args.quiet)
    server.start()
    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping DNS server...")
    finally:
        server.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
