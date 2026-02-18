"""FastAPI application that proxies requests to the Revolut X Crypto Exchange REST API."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.client import RevolutXClient, RevolutXClientError
from app.config import settings
from app.routers import balances, configuration, market_data, orders, trades

logging.basicConfig(level=settings.log_level.upper())
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.revolut = RevolutXClient()
    logger.info("Revolut X client initialised (base_url=%s)", settings.revolut_x_base_url)
    yield
    await app.state.revolut.close()
    logger.info("Revolut X client closed")


app = FastAPI(
    title="Revolut X API Proxy",
    description=(
        "REST API proxy for the Revolut X Crypto Exchange. "
        "Handles Ed25519 signing transparently and exposes "
        "typed endpoints for orders, balances, trades and market data."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(RevolutXClientError)
async def revolut_error_handler(_request: Request, exc: RevolutXClientError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(configuration.router)
app.include_router(balances.router)
app.include_router(orders.router)
app.include_router(trades.router)
app.include_router(market_data.router)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
