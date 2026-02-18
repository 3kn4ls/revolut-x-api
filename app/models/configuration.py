from __future__ import annotations

from pydantic import BaseModel


class Currency(BaseModel):
    id: str
    name: str | None = None
    type: str | None = None
    precision: int | None = None


class CurrencyPair(BaseModel):
    symbol: str
    base_currency: str | None = None
    quote_currency: str | None = None
    status: str | None = None
    min_base_size: str | None = None
    max_base_size: str | None = None
    min_quote_size: str | None = None
    max_quote_size: str | None = None
    price_precision: int | None = None
    size_precision: int | None = None
