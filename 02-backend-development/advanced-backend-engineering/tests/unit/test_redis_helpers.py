"""Unit tests for Redis cache, rate limit, and graceful degradation helpers."""

from __future__ import annotations

import fakeredis.aioredis

from shared.redis_helpers import (
    check_rate_limit,
    check_redis_health,
    delete_cached_keys,
    get_cached_json,
    set_cached_json,
)


async def test_cache_round_trip_and_invalidation() -> None:
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    try:
        assert await check_redis_health(redis) is True
        await set_cached_json(redis, "cache:product:SKU1", {"price": 49.5}, ttl_seconds=60)
        assert await get_cached_json(redis, "cache:product:SKU1") == {"price": 49.5}
        await delete_cached_keys(redis, "cache:product:SKU1")
        assert await get_cached_json(redis, "cache:product:SKU1") is None
    finally:
        await redis.aclose()


async def test_fixed_window_rate_limit_blocks_after_cap() -> None:
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    try:
        results = [
            await check_rate_limit(redis, bucket="login:test", limit=3, window_seconds=60)
            for _ in range(4)
        ]
        assert [allowed for allowed, _ in results] == [True, True, True, False]
        assert [rem for _, rem in results] == [2, 1, 0, 0]
    finally:
        await redis.aclose()


async def test_redis_none_degrades_gracefully() -> None:
    assert await check_redis_health(None) is False
    assert await get_cached_json(None, "k") is None
    await set_cached_json(None, "k", {"a": 1}, ttl_seconds=10)
    await delete_cached_keys(None, "k")
    allowed, remaining = await check_rate_limit(None, bucket="b", limit=5, window_seconds=60)
    assert allowed is True and remaining == 5
