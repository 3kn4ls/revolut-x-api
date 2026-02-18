"""Ed25519 request signing for the Revolut X API.

Revolut X uses a custom authentication scheme:
- X-Revx-Api-Key: the API key
- X-Revx-Timestamp: current time in Unix epoch milliseconds
- X-Revx-Signature: Ed25519 signature (base64) of the concatenation
  timestamp + METHOD + path + query_string + body  (no separators)
"""

from __future__ import annotations

import base64
import time
from pathlib import Path

from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat
from nacl.signing import SigningKey

from app.config import settings


def _load_signing_key(pem_path: str) -> SigningKey:
    """Load an Ed25519 private key from a PEM file and return a NaCl SigningKey."""
    from cryptography.hazmat.primitives.serialization import load_pem_private_key

    pem_bytes = Path(pem_path).read_bytes()
    private_key = load_pem_private_key(pem_bytes, password=None)
    raw = private_key.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption())
    return SigningKey(raw)


_signing_key: SigningKey | None = None


def get_signing_key() -> SigningKey:
    global _signing_key
    if _signing_key is None:
        _signing_key = _load_signing_key(settings.revolut_x_private_key_path)
    return _signing_key


def build_signature_message(
    timestamp: str,
    method: str,
    path: str,
    query_string: str = "",
    body: str = "",
) -> str:
    """Build the message string that must be signed.

    Concatenation order (no separators):
      timestamp + METHOD + path + query_string + body
    """
    return f"{timestamp}{method.upper()}{path}{query_string}{body}"


def sign_request(
    method: str,
    path: str,
    query_string: str = "",
    body: str = "",
) -> dict[str, str]:
    """Return the three auth headers needed for a Revolut X request."""
    timestamp = str(int(time.time() * 1000))
    message = build_signature_message(timestamp, method, path, query_string, body)
    signed = get_signing_key().sign(message.encode())
    signature = base64.b64encode(signed.signature).decode()
    return {
        "X-Revx-Api-Key": settings.revolut_x_api_key,
        "X-Revx-Timestamp": timestamp,
        "X-Revx-Signature": signature,
    }
