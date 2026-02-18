from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from app.models.orders import PlaceOrderRequest

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", summary="Place order", status_code=201)
async def place_order(request: Request, body: PlaceOrderRequest) -> Any:
    """Place a new order on the Revolut X exchange."""
    return await request.app.state.revolut.place_order(
        body.model_dump(exclude_none=True)
    )


@router.get("/active", summary="Get active orders")
async def get_active_orders(
    request: Request,
    symbols: str | None = None,
    states: str | None = None,
    types: str | None = None,
    side: str | None = None,
) -> Any:
    """Return active orders for the authenticated user."""
    return await request.app.state.revolut.get_active_orders(
        symbols=symbols, states=states, types=types, side=side
    )


@router.get("/{order_id}", summary="Get order by ID")
async def get_order(request: Request, order_id: str) -> Any:
    """Retrieve a specific order by its ID."""
    return await request.app.state.revolut.get_order(order_id)


@router.delete("/{order_id}", summary="Cancel order", status_code=204)
async def cancel_order(request: Request, order_id: str) -> None:
    """Cancel an active order."""
    await request.app.state.revolut.cancel_order(order_id)
