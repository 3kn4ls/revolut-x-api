from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

router = APIRouter(prefix="/market-data", tags=["Market Data"])


@router.get("/order-book", summary="Get order book snapshot (authenticated)")
async def get_order_book(
    request: Request,
    symbol: str,
    depth: int | None = None,
) -> Any:
    """Retrieve the full order book snapshot for a trading pair."""
    return await request.app.state.revolut.get_order_book(symbol=symbol, depth=depth)


@router.get("/public/order-book", summary="Get public order book")
async def get_public_order_book(request: Request, symbol: str) -> Any:
    """Retrieve the public order book (max 5 price levels)."""
    return await request.app.state.revolut.get_public_order_book(symbol=symbol)
