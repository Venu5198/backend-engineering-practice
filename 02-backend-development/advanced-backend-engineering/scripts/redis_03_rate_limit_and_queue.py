"""Stage 5: Redis fixed-window rate limiting, session storage, and job queue demo."""

from __future__ import annotations

import asyncio
import json
import os
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from redis.asyncio import Redis

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


async def check_rate_limit(
    redis: Redis, bucket: str, limit: int, window_seconds: int
) -> tuple[bool, int]:
    """Fixed-window counter: atomic INCR + EXPIRE on first hit inside the window."""
    window_id = int(time.time()) // window_seconds
    key = f"lab:ratelimit:{bucket}:{window_id}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, window_seconds + 1)
    remaining = max(0, limit - count)
    return count <= limit, remaining


async def main() -> None:
    url = (
        f"redis://:{os.getenv('REDIS_PASSWORD', '')}"
        f"@{os.getenv('REDIS_HOST', '127.0.0.1')}:{os.getenv('REDIS_PORT', '6379')}/0"
    )
    redis = Redis.from_url(url, decode_responses=True)
    try:
        # 1. Rate limiting: allow 3 login attempts per 60s
        bucket = f"login:demo-{uuid.uuid4().hex[:8]}"
        print("1. Rate limit (limit=3/60s):")
        for attempt in range(1, 5):
            allowed, remaining = await check_rate_limit(redis, bucket, limit=3, window_seconds=60)
            print(f"   attempt {attempt}: allowed={allowed}, remaining={remaining}")

        # 2. Session / token state with TTL
        jti = uuid.uuid4().hex
        session_key = f"lab:refresh:{jti}"
        await redis.set(session_key, json.dumps({"user_id": 42, "role": "customer"}), ex=120)
        exists_before = await redis.exists(session_key)
        await redis.delete(session_key)  # Logout / revoke
        exists_after = await redis.exists(session_key)
        print(
            f"2. Refresh token revoke: exists_before={exists_before}, exists_after={exists_after}"
        )

        # 3. Lightweight FIFO job queue
        queue_key = "lab:order_events"
        await redis.delete(queue_key)
        await redis.rpush(queue_key, json.dumps({"event": "order.created", "order_id": 1001}))
        await redis.rpush(queue_key, json.dumps({"event": "order.paid", "order_id": 1001}))
        print("3. FIFO job queue:")
        while (raw := await redis.lpop(queue_key)) is not None:
            print(f"   processed -> {json.loads(raw)}")

        # Cleanup rate limit key pattern
        async for k in redis.scan_iter(f"lab:ratelimit:{bucket}:*"):
            await redis.delete(k)
    finally:
        await redis.aclose()


if __name__ == "__main__":
    asyncio.run(main())
