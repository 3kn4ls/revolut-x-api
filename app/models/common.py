from __future__ import annotations

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    detail: str


class PaginationMetadata(BaseModel):
    next_cursor: str | None = None
