"""Reusable Redis helpers for caching, rate limiting, and health checks."""

from __future__ import annotations

import json
import time
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import RedisError


def build_redis_url(host: str, port: int, password: str = "", db: int = 0) -> str:
    if password:
        return f"redis://:{password}@{host}:{port}/{db}"
    return f"redis://{host}:{port}/{db}"


async def check_redis_health(redis: Redis | None) -> bool:
    if redis is None:
        return False
    try:
        return bool(await redis.ping())
    except RedisError:
        return False


async def get_cached_json(redis: Redis | None, key: str) -> Any | None:
    if redis is None:
        return None
    try:
        raw = await redis.get(key)
        return json.loads(raw) if raw is not None else None
    except (RedisError, json.JSONDecodeError):
        # Cache failure must degrade gracefully to DB lookup.
        return None


async def set_cached_json(redis: Redis | None, key: str, value: Any, ttl_seconds: int) -> None:
    if redis is None:
        return
    try:
        await redis.set(key, json.dumps(value, default=str), ex=ttl_seconds)
    except RedisError:
        return


async def delete_cached_keys(redis: Redis | None, *keys: str) -> None:
    if redis is None or not keys:
        return
    try:
        await redis.delete(*keys)
    except RedisError:
        return


async def check_rate_limit(
    redis: Redis | None,
    *,
    bucket: str,
    limit: int,
    window_seconds: int,
) -> tuple[bool, int]:
    """Fixed-window counter rate limiter. Fails open if Redis is unavailable."""
    if redis is None:
        return True, limit
    try:
        window_id = int(time.time()) // window_seconds
        key = f"rl:{bucket}:{window_id}"
        count = await redis.incr(key)
        if count == 1:
            await redis.expire(key, window_seconds + 1)
        remaining = max(0, limit - count)
        return count <= limit, remaining
    except RedisError:
        return True, limit
