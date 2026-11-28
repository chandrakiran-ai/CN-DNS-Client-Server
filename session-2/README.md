# Session 2 — CN DNS Client-Server Application

A lightweight, multi-threaded DNS client-server application built in Python using raw UDP and TCP sockets. It accepts domain name queries, resolves them through a local zone file, an in-memory TTL cache, or optional upstream DNS fallback, and returns structured responses with latency and status metadata.

## Features
- **Dual transport:** UDP, TCP, or both concurrently (`127.0.0.1:8053` by default).
- **Record types:** A, AAAA, CNAME, and ANY.
- **Thread-safe TTL cache** with per-record expiration.
- **Local zone + upstream fallback:** local entries from `dns_records.json`, with optional OS DNS fallback.
- **Flexible query format:** structured JSON or plain text.
- **Interactive and command-line client.**
- **No external dependencies:** Python standard library (Python 3.10+).

## Project Structure
- `dns_protocol.py` — shared protocol encoding, validation, and TCP framing
- `dns_server.py` — DNS server, resolver, and TTL cache
- `dns_client.py` — interactive and CLI DNS client
- `dns_records.json` — local DNS zone database
- `test_dns_app.py` — unit and socket integration tests
- `screenshots/` — demonstration screenshots (the supplied replacement images are still to be uploaded)

## Run the server
```bash
python dns_server.py
```

## Run the client (in a second terminal)
```bash
python dns_client.py
```

## Run tests
```bash
python -m unittest discover -v
```

Use `--protocol tcp` with the client for TCP. The server supports `--protocol udp`, `--protocol tcp`, or `--protocol both`.
