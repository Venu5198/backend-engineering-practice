"""FastAPI dependencies for Order Service (JWT auth, RBAC, DB, Redis, ProductClient)."""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.product_client import ProductClient
from app.config import Settings, get_settings
from shared.errors import ForbiddenError, UnauthorizedError
from shared.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Actor:
    user_id: int
    role: str


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.session_factory() as session:
        yield session


def get_redis(request: Request) -> Redis | None:
    return getattr(request.app.state, "redis", None)


def get_product_client(request: Request) -> ProductClient:
    return request.app.state.product_client


def get_current_actor(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
) -> Actor:
    if credentials is None:
        raise UnauthorizedError("Missing Bearer token.")
    payload = decode_token(
        credentials.credentials,
        secret_key=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        expected_type="access",
    )
    return Actor(user_id=int(payload["sub"]), role=str(payload.get("role", "customer")))


def require_admin(actor: Actor = Depends(get_current_actor)) -> Actor:
    if actor.role != "admin":
        raise ForbiddenError("Admin role required.")
    return actor
