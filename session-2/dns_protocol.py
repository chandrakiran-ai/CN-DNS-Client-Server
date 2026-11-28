"""Shared DNS application protocol, validation, and framing helpers."""

from __future__ import annotations
import json
import random
import re
import socket
from typing import Any

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8053
BUFFER_SIZE = 4096
SUPPORTED_RECORD_TYPES = ("A", "AAAA", "CNAME", "ANY")
STATUS_NOERROR = "NOERROR"
STATUS_NXDOMAIN = "NXDOMAIN"
STATUS_FORMERR = "FORMERR"
STATUS_SERVFAIL = "SERVFAIL"
STATUS_NOTIMP = "NOTIMP"
_LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


def normalize_domain(domain: str) -> str:
    return domain.strip().rstrip(".").lower()


def is_valid_domain(domain: str) -> bool:
    name = normalize_domain(domain)
    return bool(name) and len(name) <= 253 and all(_LABEL_RE.match(x) for x in name.split("."))


def build_query(domain: str, record_type: str = "A", query_id: int | None = None) -> dict[str, Any]:
    return {"id": query_id if query_id is not None else random.randint(1000, 65535),
            "domain": normalize_domain(domain), "record_type": record_type.strip().upper()}


def build_response(*, query_id, domain, record_type, status, answers=None, records=None,
                   cname_chain=None, ttl=0, source="NONE", error=None):
    data = {"id": query_id, "domain": domain, "record_type": record_type, "status": status,
            "answers": answers if answers is not None else [], "ttl": ttl, "source": source}
    if records is not None:
        data["records"] = records
    if cname_chain:
        data["cname_chain"] = cname_chain
    if error:
        data["error"] = error
    return data


def encode_message(payload: dict[str, Any]) -> bytes:
    return (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")


def decode_response(raw: bytes) -> dict[str, Any]:
    text = raw.decode("utf-8", errors="replace").strip()
    if not text:
        raise ValueError("Empty response received from server.")
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Response payload must be a JSON object.")
    return data


def decode_request(raw: bytes):
    text = raw.decode("utf-8", errors="replace").strip()
    if not text:
        return None, "Empty DNS query."
    if text.startswith("{"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            return None, f"Malformed JSON query: {exc}"
        if not isinstance(data, dict) or not isinstance(data.get("domain"), str) or not data["domain"].strip():
            return None, "Missing or invalid domain field."
        kind = data.get("record_type", "A")
        if not isinstance(kind, str) or not kind.strip():
            return None, "Invalid record_type field."
        query_id = data.get("id")
        if query_id is not None and not isinstance(query_id, int):
            return None, "Query id must be an integer."
        return {"id": query_id, "domain": normalize_domain(data["domain"]),
                "record_type": kind.strip().upper()}, None
    parts = text.split()
    if len(parts) > 2:
        return None, "Query must be '<domain>' or '<domain> <record_type>'."
    return {"id": None, "domain": normalize_domain(parts[0]),
            "record_type": parts[1].upper() if len(parts) == 2 else "A"}, None


def recv_line(sock: socket.socket, max_bytes: int = 65536) -> bytes:
    chunks, total = [], 0
    while total < max_bytes:
        chunk = sock.recv(BUFFER_SIZE)
        if not chunk:
            break
        pos = chunk.find(b"\n")
        if pos >= 0:
            chunks.append(chunk[:pos + 1])
            break
        chunks.append(chunk)
        total += len(chunk)
    return b"".join(chunks)
