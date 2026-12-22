"""Stage 3: Redis fundamentals demo (Strings, Hashes, Lists, Sets, Sorted Sets, TTL)."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from redis.asyncio import Redis

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def build_redis_url() -> str:
    host = os.getenv("REDIS_HOST", "127.0.0.1")
    port = os.getenv("REDIS_PORT", "6379")
    password = os.getenv("REDIS_PASSWORD", "")
    db = os.getenv("REDIS_DB", "0")
    return f"redis://:{password}@{host}:{port}/{db}" if password else f"redis://{host}:{port}/{db}"


async def main() -> None:
    client = Redis.from_url(build_redis_url(), decode_responses=True)
    try:
        pong = await client.ping()
        print(f"1. PING -> {pong}")

        # String + TTL
        await client.set("lab:product:1", json.dumps({"name": "Keyboard", "price": 79.99}), ex=30)
        print(f"2. GET  -> {await client.get('lab:product:1')}")
        print(f"3. TTL  -> {await client.ttl('lab:product:1')}s")

        # Atomic counter
        await client.set("lab:counter", 0, ex=60)
        c1 = await client.incr("lab:counter")
        c2 = await client.incrby("lab:counter", 4)
        print(f"4. INCR -> {c1}, INCRBY 4 -> {c2}")

        # Hash (small structured object)
        await client.hset("lab:session:abc", mapping={"user_id": "101", "role": "customer"})
        await client.expire("lab:session:abc", 60)
        print(f"5. HGETALL -> {await client.hgetall('lab:session:abc')}")

        # List (FIFO queue: LPUSH + RPOP)
        await client.lpush("lab:jobs", "send_receipt:order_1", "notify_warehouse:order_1")
        job = await client.rpop("lab:jobs")
        print(f"6. FIFO POP -> {job}, remaining -> {await client.llen('lab:jobs')}")

        # Set (unique values)
        await client.sadd("lab:tags", "electronics", "audio", "electronics")
        print(f"7. SMEMBERS -> {sorted(await client.smembers('lab:tags'))}")

        # Sorted Set (ranked leaderboard)
        await client.zadd("lab:top_products", {"keyboard": 15, "mouse": 42, "monitor": 27})
        top = await client.zrevrange("lab:top_products", 0, -1, withscores=True)
        print(f"8. TOP PRODUCTS -> {top}")

        # Cleanup
        deleted = await client.delete(
            "lab:product:1",
            "lab:counter",
            "lab:session:abc",
            "lab:jobs",
            "lab:tags",
            "lab:top_products",
        )
        print(f"9. CLEANUP deleted keys -> {deleted}")
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
