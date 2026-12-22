"""Stage 4: Cache-aside pattern, TTL expiration, and cache invalidation demo."""

from __future__ import annotations

import asyncio
import json
import os
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from redis.asyncio import Redis

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

FAKE_DB: dict[str, dict[str, Any]] = {
    "sku-100": {"sku": "sku-100", "name": "Mechanical Keyboard", "price": 99.99, "stock": 12},
}


async def read_from_db(sku: str) -> dict[str, Any] | None:
    """Simulate a slow database lookup (~40ms)."""
    await asyncio.sleep(0.04)
    return FAKE_DB.get(sku)


async def get_product_cache_aside(
    redis: Redis, sku: str, ttl_seconds: int = 30
) -> tuple[dict[str, Any] | None, str]:
    """Cache-aside: check Redis first, fall back to DB, populate Redis with TTL."""
    key = f"lab:cache:product:{sku}"
    cached = await redis.get(key)
    if cached is not None:
        return json.loads(cached), "HIT"

    product = await read_from_db(sku)
    if product is not None:
        await redis.set(key, json.dumps(product), ex=ttl_seconds)
    return product, "MISS"


async def update_product_price(redis: Redis, sku: str, new_price: float) -> None:
    """Write-to-DB first, then invalidate cache so stale prices are never served."""
    if sku in FAKE_DB:
        FAKE_DB[sku]["price"] = new_price
    await redis.delete(f"lab:cache:product:{sku}")


async def main() -> None:
    url = (
        f"redis://:{os.getenv('REDIS_PASSWORD', '')}"
        f"@{os.getenv('REDIS_HOST', '127.0.0.1')}:{os.getenv('REDIS_PORT', '6379')}/0"
    )
    redis = Redis.from_url(url, decode_responses=True)
    try:
        key = "lab:cache:product:sku-100"
        await redis.delete(key)

        t0 = time.perf_counter()
        p1, s1 = await get_product_cache_aside(redis, "sku-100")
        t1 = (time.perf_counter() - t0) * 1000
        print(f"1. First read  [{s1}] ({t1:.1f} ms) -> price={p1['price']}")

        t0 = time.perf_counter()
        p2, s2 = await get_product_cache_aside(redis, "sku-100")
        t2 = (time.perf_counter() - t0) * 1000
        ttl = await redis.ttl(key)
        print(f"2. Second read [{s2}] ({t2:.1f} ms) -> price={p2['price']} (ttl={ttl}s)")

        await update_product_price(redis, "sku-100", 84.99)
        p3, s3 = await get_product_cache_aside(redis, "sku-100")
        print(f"3. After invalidation [{s3}] -> price={p3['price']} (fresh from DB)")

        await redis.delete(key)
    finally:
        await redis.aclose()


if __name__ == "__main__":
    asyncio.run(main())
