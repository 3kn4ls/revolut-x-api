from __future__ import annotations

from pydantic import BaseModel


class Balance(BaseModel):
    currency: str
    available: str
    reserved: str
    total: str
