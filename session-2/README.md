# Session 2 — CN DNS Client-Server Application

A Python DNS client-server application using UDP and TCP sockets. It accepts domain-name queries, resolves them using local zone records, an in-memory TTL cache, or optional upstream DNS lookup, and returns structured responses.

## Features
- UDP, TCP, or both transports
- A, AAAA, CNAME, and ANY record types
- Thread-safe TTL cache
- Local zone records with optional upstream DNS fallback
- Interactive and command-line client
- Python standard library only (Python 3.10+)

## Files
- `dns_protocol.py` — shared protocol encoding, validation, and TCP framing
- `dns_server.py` — DNS server and resolver
- `dns_client.py` — interactive and CLI client
- `dns_records.json` — local DNS records
- `test_dns_app.py` — unit and socket integration tests
- `screenshots/` — demonstration screenshots

## Run
Start the server in one terminal:
```bash
cd session-2
python dns_server.py
```

Start the client in another terminal:
```bash
cd session-2
python dns_client.py
```

Run tests:
```bash
python -m unittest discover -v
```

The default server address is `127.0.0.1:8053`. The client defaults to UDP; use `--protocol tcp` to use TCP.
