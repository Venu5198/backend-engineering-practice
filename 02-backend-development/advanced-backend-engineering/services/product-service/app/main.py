"""FastAPI application factory and lifespan for Product Service."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from redis.asyncio import Redis

from app.config import Settings, get_settings
from app.database import check_mongo_health, create_mongo_client, ensure_indexes
from app.routes import product_routes
from shared.errors import register_exception_handlers
from shared.logging_config import configure_logging
from shared.middleware import RequestContextMiddleware
from shared.redis_helpers import check_redis_health


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or get_settings()
    configure_logging(cfg.service_name, cfg.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        mongo_client = create_mongo_client(cfg.resolved_mongo_uri)
        collection = mongo_client[cfg.mongo_db_name]["products"]
        await ensure_indexes(collection)
        redis = Redis.from_url(cfg.resolved_redis_url, decode_responses=True)

        app.state.mongo_client = mongo_client
        app.state.products_collection = collection
        app.state.redis = redis
        try:
            yield
        finally:
            await redis.aclose()
            await mongo_client.close()

    app = FastAPI(
        title="E-commerce Product Service",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    @app.get("/health", tags=["health"])
    async def health() -> JSONResponse:
        mongo_ok = await check_mongo_health(getattr(app.state, "mongo_client", None))
        redis_ok = await check_redis_health(getattr(app.state, "redis", None))
        healthy = mongo_ok and redis_ok
        code = status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE
        return JSONResponse(
            status_code=code,
            content={
                "service": cfg.service_name,
                "status": "ok" if healthy else "degraded",
                "dependencies": {"mongodb": mongo_ok, "redis": redis_ok},
            },
        )

    app.include_router(product_routes.router)
    return app


app = create_app()
