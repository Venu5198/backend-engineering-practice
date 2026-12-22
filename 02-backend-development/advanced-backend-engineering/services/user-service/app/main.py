"""FastAPI application factory and lifespan for User Service."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from redis.asyncio import Redis

from app.config import Settings, get_settings
from app.database import check_database_health, create_engine, create_session_factory
from app.routes import auth_routes, user_routes
from shared.errors import register_exception_handlers
from shared.logging_config import configure_logging
from shared.middleware import RequestContextMiddleware
from shared.redis_helpers import check_redis_health


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or get_settings()
    configure_logging(cfg.service_name, cfg.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(cfg.postgres_async_url)
        redis = Redis.from_url(cfg.resolved_redis_url, decode_responses=True)
        app.state.engine = engine
        app.state.session_factory = create_session_factory(engine)
        app.state.redis = redis
        try:
            yield
        finally:
            await redis.aclose()
            await engine.dispose()

    app = FastAPI(
        title="E-commerce User Service",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    @app.get("/health", tags=["health"])
    async def health() -> JSONResponse:
        db_ok = await check_database_health(getattr(app.state, "engine", None))
        redis_ok = await check_redis_health(getattr(app.state, "redis", None))
        healthy = db_ok and redis_ok
        code = status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE
        return JSONResponse(
            status_code=code,
            content={
                "service": cfg.service_name,
                "status": "ok" if healthy else "degraded",
                "dependencies": {"postgres": db_ok, "redis": redis_ok},
            },
        )

    app.include_router(auth_routes.router)
    app.include_router(user_routes.router)
    return app


app = create_app()
