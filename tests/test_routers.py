"""Integration tests for all FastAPI routers (Revolut client is mocked)."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient


# -- Health ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


# -- Configuration -----------------------------------------------------------


@pytest.mark.asyncio
async def test_get_currencies(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_currencies.return_value = [{"id": "BTC", "name": "Bitcoin"}]

    resp = await client.get("/configuration/currencies")
    assert resp.status_code == 200
    assert resp.json()[0]["id"] == "BTC"
    mock.get_currencies.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_currency_pairs(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_currency_pairs.return_value = [{"symbol": "BTC-USD"}]

    resp = await client.get("/configuration/symbols")
    assert resp.status_code == 200
    assert resp.json()[0]["symbol"] == "BTC-USD"


# -- Balances ----------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_balances(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_balances.return_value = [
        {"currency": "BTC", "available": "1.5", "reserved": "0", "total": "1.5"}
    ]

    resp = await client.get("/balances")
    assert resp.status_code == 200
    data = resp.json()
    assert data[0]["currency"] == "BTC"
    assert data[0]["available"] == "1.5"


# -- Orders ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_place_order(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.place_order.return_value = {"id": "ord-1", "state": "pending_new"}

    body = {
        "client_order_id": "cli-1",
        "symbol": "BTC-USD",
        "side": "BUY",
        "order_configuration": {"limit": {"base_size": "0.1", "price": "90000"}},
    }
    resp = await client.post("/orders", json=body)
    assert resp.status_code == 201
    assert resp.json()["id"] == "ord-1"
    mock.place_order.assert_awaited_once()


@pytest.mark.asyncio
async def test_place_order_validation_error(client: AsyncClient):
    # Missing required fields
    resp = await client.post("/orders", json={"symbol": "BTC-USD"})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_get_active_orders(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_active_orders.return_value = [{"id": "ord-1"}]

    resp = await client.get("/orders/active", params={"symbols": "BTC-USD"})
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    mock.get_active_orders.assert_awaited_once_with(
        symbols="BTC-USD", states=None, types=None, side=None
    )


@pytest.mark.asyncio
async def test_get_order_by_id(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_order.return_value = {"id": "ord-42", "state": "filled"}

    resp = await client.get("/orders/ord-42")
    assert resp.status_code == 200
    assert resp.json()["state"] == "filled"


@pytest.mark.asyncio
async def test_cancel_order(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.cancel_order.return_value = None

    resp = await client.delete("/orders/ord-42")
    assert resp.status_code == 204
    mock.cancel_order.assert_awaited_once_with("ord-42")


# -- Trades ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_public_trades(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_public_trades.return_value = [{"id": "t1", "price": "90000"}]

    resp = await client.get("/trades/public", params={"symbol": "BTC-USD"})
    assert resp.status_code == 200
    assert resp.json()[0]["id"] == "t1"


@pytest.mark.asyncio
async def test_get_public_trades_missing_symbol(client: AsyncClient):
    resp = await client.get("/trades/public")
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_get_client_trades(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_client_trades.return_value = {"data": [{"id": "ct1"}], "metadata": None}

    resp = await client.get("/trades/private", params={"symbol": "ETH-USD", "limit": 10})
    assert resp.status_code == 200
    assert resp.json()["data"][0]["id"] == "ct1"


# -- Market Data -------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_order_book(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_order_book.return_value = {"symbol": "BTC-USD", "asks": [], "bids": []}

    resp = await client.get("/market-data/order-book", params={"symbol": "BTC-USD"})
    assert resp.status_code == 200
    assert resp.json()["symbol"] == "BTC-USD"


@pytest.mark.asyncio
async def test_get_order_book_missing_symbol(client: AsyncClient):
    resp = await client.get("/market-data/order-book")
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_get_public_order_book(client: AsyncClient):
    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_public_order_book.return_value = {"symbol": "BTC-USD", "asks": [], "bids": []}

    resp = await client.get("/market-data/public/order-book", params={"symbol": "BTC-USD"})
    assert resp.status_code == 200


# -- Error propagation -------------------------------------------------------


@pytest.mark.asyncio
async def test_revolut_error_propagates(client: AsyncClient):
    from app.client import RevolutXClientError

    mock: AsyncMock = client._mock_revolut  # type: ignore[attr-defined]
    mock.get_balances.side_effect = RevolutXClientError(403, {"message": "Forbidden"})

    resp = await client.get("/balances")
    assert resp.status_code == 403
    assert resp.json()["detail"]["message"] == "Forbidden"
