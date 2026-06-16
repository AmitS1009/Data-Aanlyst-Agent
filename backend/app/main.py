from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from app.api.v1.router import api_router
from app.core.config import settings
from app.observability.logging import configure_logging, get_logger
from app.observability.tracing import configure_tracing

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    logger.info("service_starting", environment=settings.environment)
    yield
    logger.info("service_stopping")


app = FastAPI(
    title="Data Analyst Agents API",
    version="0.1.0",
    description="Autonomous multi-agent data analysis platform.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
configure_tracing(app)

app.include_router(api_router, prefix="/api/v1")
app.mount("/metrics", make_asgi_app())


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "data-analyst-agents"}
