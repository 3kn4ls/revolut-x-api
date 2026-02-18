from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient


def _generate_test_key() -> str:
    """Generate an Ed25519 PEM private key in a temp file; return its path."""
    tmp = tempfile.NamedTemporaryFile(suffix=".pem", delete=False)
    tmp.close()
    subprocess.run(
        ["openssl", "genpkey", "-algorithm", "Ed25519", "-out", tmp.name],
        check=True,
        capture_output=True,
    )
    return tmp.name


# Generate key ONCE and set env vars before any app module is imported.
_TEST_KEY_PATH = _generate_test_key()

os.environ["REVOLUT_X_API_KEY"] = "test-api-key-0000000000000000000000000000000000000000"
os.environ["REVOLUT_X_BASE_URL"] = "https://test.revolut.com"
os.environ["REVOLUT_X_PRIVATE_KEY_PATH"] = _TEST_KEY_PATH


@pytest.fixture(scope="session", autouse=True)
def _cleanup_key():
    yield
    Path(_TEST_KEY_PATH).unlink(missing_ok=True)


@pytest.fixture(autouse=True)
def _reset_signing_key():
    """Reset the cached signing key so each test picks up the test PEM."""
    import app.auth as auth_mod

    auth_mod._signing_key = None
    yield
    auth_mod._signing_key = None


@pytest.fixture()
def _patch_signing():
    """Explicit marker for tests that need signing (kept for readability)."""
    yield


@pytest.fixture()
async def client():
    """Provide an httpx.AsyncClient bound to the FastAPI app (no network)."""
    from app.main import app

    mock_revolut = AsyncMock()
    app.state.revolut = mock_revolut

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac._mock_revolut = mock_revolut  # type: ignore[attr-defined]
        yield ac
