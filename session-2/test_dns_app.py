"""Unit tests for the DNS protocol and resolver."""

import unittest
from dns_protocol import decode_request, is_valid_domain, normalize_domain
from dns_server import DNSResolver


class TestDNSProtocol(unittest.TestCase):
    def test_normalization_and_validation(self):
        self.assertEqual(normalize_domain(" Example.COM. "), "example.com")
        self.assertTrue(is_valid_domain("example.com"))
        self.assertFalse(is_valid_domain("bad..example.com"))

    def test_plain_text_query(self):
        query, error = decode_request(b"example.com")
        self.assertIsNone(error)
        self.assertEqual(query["record_type"], "A")

    def test_json_query(self):
        query, error = decode_request(b'{"domain":"web.local","record_type":"AAAA"}')
        self.assertIsNone(error)
        self.assertEqual(query["record_type"], "AAAA")


class TestResolver(unittest.TestCase):
    def test_local_record(self):
        resolver = DNSResolver(records={"web.local": {"A": ["192.168.1.20"]}}, allow_upstream=False)
        result = resolver.resolve("web.local")
        self.assertEqual(result["answers"], ["192.168.1.20"])
        self.assertEqual(result["status"], "NOERROR")

    def test_missing_domain(self):
        resolver = DNSResolver(records={}, allow_upstream=False)
        self.assertEqual(resolver.resolve("missing.local")["status"], "NXDOMAIN")


if __name__ == "__main__":
    unittest.main()
