"""Async HTTP client for the Revolut X Crypto Exchange REST API."""

from __future__ import annotations

import json
import logging
from typing import Any
from urllib.parse import urlencode

import httpx

from app.auth import sign_request
from app.config import settings

logger = logging.getLogger(__name__)

API_PREFIX = "/api/1.0"


class RevolutXClientError(Exception):
    """Raised when the Revolut X API returns an error response."""

    def __init__(self, status_code: int, detail: Any) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Revolut X API error {status_code}: {detail}")


class RevolutXClient:
    """Thin async wrapper around the Revolut X REST API."""

    def __init__(self, base_url: str | None = None) -> None:
        self._base_url = (base_url or settings.revolut_x_base_url).rstrip("/")
        self._http = httpx.AsyncClient(base_url=self._base_url, timeout=30.0)

    async def close(self) -> None:
        await self._http.aclose()

    # -- low-level helpers ---------------------------------------------------

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> Any:
        full_path = f"{API_PREFIX}{path}"

        query_string = ""
        if params:
            # Remove None values before encoding
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                query_string = urlencode(clean, doseq=True)

        body_str = ""
        if json_body is not None:
            body_str = json.dumps(json_body, separators=(",", ":"))

        headers = sign_request(method, full_path, query_string, body_str)
        headers["Content-Type"] = "application/json"

        url = full_path
        if query_string:
            url = f"{full_path}?{query_string}"

        logger.debug("Revolut X %s %s", method, url)

        response = await self._http.request(
            method,
            url,
            content=body_str.encode() if body_str else None,
            headers=headers,
        )

        if response.status_code >= 400:
            try:
                detail = response.json()
            except Exception:
                detail = response.text
            raise RevolutXClientError(response.status_code, detail)

        if response.status_code == 204:
            return None
        return response.json()

    # -- Configuration -------------------------------------------------------

    async def get_currencies(self) -> Any:
        return await self._request("GET", "/currencies")

    async def get_currency_pairs(self) -> Any:
        return await self._request("GET", "/symbols")

    # -- Balances ------------------------------------------------------------

    async def get_balances(self) -> Any:
        return await self._request("GET", "/balances")

    # -- Orders --------------------------------------------------------------

    async def place_order(self, order: dict[str, Any]) -> Any:
        return await self._request("POST", "/orders", json_body=order)

    async def get_active_orders(
        self,
        symbols: str | None = None,
        states: str | None = None,
        types: str | None = None,
        side: str | None = None,
    ) -> Any:
        params: dict[str, Any] = {}
        if symbols:
            params["symbols"] = symbols
        if states:
            params["states"] = states
        if types:
            params["types"] = types
        if side:
            params["side"] = side
        return await self._request("GET", "/orders/active", params=params or None)

    async def get_order(self, order_id: str) -> Any:
        return await self._request("GET", f"/orders/{order_id}")

    async def cancel_order(self, order_id: str) -> Any:
        return await self._request("DELETE", f"/orders/{order_id}")

    # -- Trades --------------------------------------------------------------

    async def get_public_trades(
        self,
        symbol: str,
        start_date: int | None = None,
        end_date: int | None = None,
    ) -> Any:
        params: dict[str, Any] = {"symbol": symbol}
        if start_date is not None:
            params["start_date"] = start_date
        if end_date is not None:
            params["end_date"] = end_date
        return await self._request("GET", "/trades", params=params)

    async def get_client_trades(
        self,
        symbol: str | None = None,
        start_date: int | None = None,
        end_date: int | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> Any:
        params: dict[str, Any] = {}
        if symbol:
            params["symbol"] = symbol
        if start_date is not None:
            params["start_date"] = start_date
        if end_date is not None:
            params["end_date"] = end_date
        if cursor:
            params["cursor"] = cursor
        if limit is not None:
            params["limit"] = limit
        return await self._request("GET", "/trades/private", params=params or None)

    # -- Market Data ---------------------------------------------------------

    async def get_order_book(self, symbol: str, depth: int | None = None) -> Any:
        params: dict[str, Any] = {"symbol": symbol}
        if depth is not None:
            params["depth"] = depth
        return await self._request("GET", "/order-book", params=params)

    async def get_public_order_book(self, symbol: str) -> Any:
        params: dict[str, Any] = {"symbol": symbol}
        return await self._request("GET", "/public/order-book", params=params)
