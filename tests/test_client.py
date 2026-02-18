"""Tests for the low-level RevolutXClient (mocked HTTP)."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from app.client import RevolutXClient, RevolutXClientError


@pytest.fixture()
def revolut_client(_patch_signing) -> RevolutXClient:
    return RevolutXClient(base_url="https://mock.revolut.com")


@respx.mock
@pytest.mark.asyncio
async def test_get_currencies(revolut_client: RevolutXClient):
    payload = [{"id": "BTC", "name": "Bitcoin"}]
    respx.get("https://mock.revolut.com/api/1.0/currencies").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_currencies()
    assert result == payload


@respx.mock
@pytest.mark.asyncio
async def test_get_currency_pairs(revolut_client: RevolutXClient):
    payload = [{"symbol": "BTC-USD", "status": "active"}]
    respx.get("https://mock.revolut.com/api/1.0/symbols").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_currency_pairs()
    assert result == payload


@respx.mock
@pytest.mark.asyncio
async def test_get_balances(revolut_client: RevolutXClient):
    payload = [{"currency": "BTC", "available": "1.5", "reserved": "0.5", "total": "2.0"}]
    respx.get("https://mock.revolut.com/api/1.0/balances").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_balances()
    assert result == payload


@respx.mock
@pytest.mark.asyncio
async def test_place_order(revolut_client: RevolutXClient):
    order_body = {
        "client_order_id": "abc-123",
        "symbol": "BTC-USD",
        "side": "BUY",
        "order_configuration": {"limit": {"base_size": "0.1", "price": "90000"}},
    }
    response_payload = {"id": "order-1", **order_body, "state": "pending_new"}
    respx.post("https://mock.revolut.com/api/1.0/orders").mock(
        return_value=httpx.Response(201, json=response_payload)
    )
    result = await revolut_client.place_order(order_body)
    assert result["id"] == "order-1"


@respx.mock
@pytest.mark.asyncio
async def test_get_active_orders(revolut_client: RevolutXClient):
    payload = [{"id": "order-1", "state": "new"}]
    respx.get("https://mock.revolut.com/api/1.0/orders/active").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_active_orders(symbols="BTC-USD")
    assert len(result) == 1


@respx.mock
@pytest.mark.asyncio
async def test_get_order(revolut_client: RevolutXClient):
    payload = {"id": "order-42", "state": "filled"}
    respx.get("https://mock.revolut.com/api/1.0/orders/order-42").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_order("order-42")
    assert result["state"] == "filled"


@respx.mock
@pytest.mark.asyncio
async def test_cancel_order(revolut_client: RevolutXClient):
    respx.delete("https://mock.revolut.com/api/1.0/orders/order-42").mock(
        return_value=httpx.Response(204)
    )
    result = await revolut_client.cancel_order("order-42")
    assert result is None


@respx.mock
@pytest.mark.asyncio
async def test_get_public_trades(revolut_client: RevolutXClient):
    payload = [{"id": "t1", "price": "90000", "size": "0.01"}]
    respx.get("https://mock.revolut.com/api/1.0/trades").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_public_trades(symbol="BTC-USD")
    assert result[0]["id"] == "t1"


@respx.mock
@pytest.mark.asyncio
async def test_get_client_trades(revolut_client: RevolutXClient):
    payload = {"data": [{"id": "ct1"}], "metadata": {"next_cursor": None}}
    respx.get("https://mock.revolut.com/api/1.0/trades/private").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_client_trades(symbol="BTC-USD")
    assert result["data"][0]["id"] == "ct1"


@respx.mock
@pytest.mark.asyncio
async def test_get_order_book(revolut_client: RevolutXClient):
    payload = {"symbol": "BTC-USD", "asks": [], "bids": []}
    respx.get("https://mock.revolut.com/api/1.0/order-book").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_order_book(symbol="BTC-USD")
    assert result["symbol"] == "BTC-USD"


@respx.mock
@pytest.mark.asyncio
async def test_get_public_order_book(revolut_client: RevolutXClient):
    payload = {"symbol": "BTC-USD", "asks": [], "bids": []}
    respx.get("https://mock.revolut.com/api/1.0/public/order-book").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = await revolut_client.get_public_order_book(symbol="BTC-USD")
    assert result["symbol"] == "BTC-USD"


@respx.mock
@pytest.mark.asyncio
async def test_error_response_raises(revolut_client: RevolutXClient):
    respx.get("https://mock.revolut.com/api/1.0/balances").mock(
        return_value=httpx.Response(401, json={"message": "Unauthorized"})
    )
    with pytest.raises(RevolutXClientError) as exc_info:
        await revolut_client.get_balances()
    assert exc_info.value.status_code == 401
