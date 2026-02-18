from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

router = APIRouter(prefix="/trades", tags=["Trades"])


@router.get("/public", summary="Get public trades (market history)")
async def get_public_trades(
    request: Request,
    symbol: str,
    start_date: int | None = None,
    end_date: int | None = None,
) -> Any:
    """Retrieve public trades for a given symbol (up to 1-week window)."""
    return await request.app.state.revolut.get_public_trades(
        symbol=symbol, start_date=start_date, end_date=end_date
    )


@router.get("/private", summary="Get client trades (fills)")
async def get_client_trades(
    request: Request,
    symbol: str | None = None,
    start_date: int | None = None,
    end_date: int | None = None,
    cursor: str | None = None,
    limit: int | None = None,
) -> Any:
    """Retrieve the trade history (fills) for the authenticated client."""
    return await request.app.state.revolut.get_client_trades(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        cursor=cursor,
        limit=limit,
    )
