from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

router = APIRouter(prefix="/balances", tags=["Balances"])


@router.get("", summary="Get all balances")
async def get_balances(request: Request) -> Any:
    """Return crypto exchange account balances for the authenticated user."""
    return await request.app.state.revolut.get_balances()
