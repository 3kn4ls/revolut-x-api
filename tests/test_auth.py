"""Tests for the Ed25519 authentication / signing module."""

from __future__ import annotations

import base64

from nacl.signing import VerifyKey

from app.auth import build_signature_message, get_signing_key, sign_request


class TestBuildSignatureMessage:
    def test_get_request(self):
        msg = build_signature_message("1700000000000", "GET", "/api/1.0/balances")
        assert msg == "1700000000000GET/api/1.0/balances"

    def test_get_with_query(self):
        msg = build_signature_message(
            "1700000000000", "GET", "/api/1.0/orders/active", "symbols=BTC-USD"
        )
        assert msg == "1700000000000GET/api/1.0/orders/activesymbols=BTC-USD"

    def test_post_with_body(self):
        body = '{"symbol":"BTC-USD","side":"BUY"}'
        msg = build_signature_message("1700000000000", "POST", "/api/1.0/orders", body=body)
        assert msg == f"1700000000000POST/api/1.0/orders{body}"

    def test_no_separators(self):
        msg = build_signature_message("123", "DELETE", "/api/1.0/orders/abc", "x=1", '{"a":1}')
        assert " " not in msg
        assert "\n" not in msg
        assert msg == '123DELETE/api/1.0/orders/abcx=1{"a":1}'


class TestSignRequest:
    def test_returns_required_headers(self, _patch_signing):
        headers = sign_request("GET", "/api/1.0/balances")
        assert "X-Revx-Api-Key" in headers
        assert "X-Revx-Timestamp" in headers
        assert "X-Revx-Signature" in headers

    def test_signature_is_valid_base64(self, _patch_signing):
        headers = sign_request("GET", "/api/1.0/balances")
        raw = base64.b64decode(headers["X-Revx-Signature"])
        assert len(raw) == 64  # Ed25519 signature is 64 bytes

    def test_signature_verifies(self, _patch_signing):
        headers = sign_request("GET", "/api/1.0/balances")
        sig = base64.b64decode(headers["X-Revx-Signature"])
        ts = headers["X-Revx-Timestamp"]
        message = build_signature_message(ts, "GET", "/api/1.0/balances")
        verify_key = get_signing_key().verify_key
        # Will raise if invalid
        verify_key.verify(message.encode(), sig)

    def test_timestamp_is_millis(self, _patch_signing):
        headers = sign_request("GET", "/api/1.0/balances")
        ts = int(headers["X-Revx-Timestamp"])
        # Should be > 2020-01-01 in ms
        assert ts > 1_577_836_800_000
