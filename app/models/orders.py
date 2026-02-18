from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class TimeInForce(str, Enum):
    GTC = "gtc"
    IOC = "ioc"
    FOK = "fok"


class OrderState(str, Enum):
    PENDING_NEW = "pending_new"
    NEW = "new"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    REPLACED = "replaced"


class LimitOrderConfig(BaseModel):
    base_size: str | None = None
    quote_size: str | None = None
    price: str


class MarketOrderConfig(BaseModel):
    base_size: str | None = None
    quote_size: str | None = None


class OrderConfiguration(BaseModel):
    limit: LimitOrderConfig | None = None
    market: MarketOrderConfig | None = None


class PlaceOrderRequest(BaseModel):
    client_order_id: str
    symbol: str
    side: OrderSide
    order_configuration: OrderConfiguration
    exec_inst: list[str] = Field(default_factory=list)


class Order(BaseModel):
    id: str | None = None
    client_order_id: str | None = None
    symbol: str | None = None
    side: str | None = None
    type: str | None = None
    state: str | None = None
    time_in_force: str | None = None
    order_configuration: dict[str, Any] | None = None
    exec_inst: list[str] | None = None
    created_at: int | None = None
    updated_at: int | None = None
    replaced_by: str | None = None
    replaces: str | None = None
    filled_size: str | None = None
    avg_price: str | None = None
