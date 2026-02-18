from __future__ import annotations

from pydantic import BaseModel


class OrderBookLevel(BaseModel):
    price: str
    size: str


class OrderBook(BaseModel):
    symbol: str | None = None
    asks: list[OrderBookLevel] = []
    bids: list[OrderBookLevel] = []
    venue: str | None = None
    trading_system: str | None = None
    timestamp: int | str | None = None
