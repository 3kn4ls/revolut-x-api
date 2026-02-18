from __future__ import annotations

from pydantic import BaseModel

from app.models.common import PaginationMetadata


class PublicTrade(BaseModel):
    id: str | None = None
    symbol: str | None = None
    price: str | None = None
    size: str | None = None
    side: str | None = None
    timestamp: int | None = None


class ClientTrade(BaseModel):
    id: str | None = None
    order_id: str | None = None
    symbol: str | None = None
    side: str | None = None
    price: str | None = None
    price_currency: str | None = None
    size: str | None = None
    fee: str | None = None
    fee_currency: str | None = None
    venue: str | None = None
    timestamp: int | None = None


class ClientTradesResponse(BaseModel):
    data: list[ClientTrade]
    metadata: PaginationMetadata | None = None
