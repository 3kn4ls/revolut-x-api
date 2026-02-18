from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

router = APIRouter(prefix="/configuration", tags=["Configuration"])


@router.get("/currencies", summary="Get all currencies")
async def get_currencies(request: Request) -> Any:
    """Return the configuration for all currencies used on the exchange."""
    return await request.app.state.revolut.get_currencies()


@router.get("/symbols", summary="Get all currency pairs")
async def get_currency_pairs(request: Request) -> Any:
    """Return the configuration for all traded currency pairs."""
    return await request.app.state.revolut.get_currency_pairs()
