"""Stage 23: Simple latency benchmark comparing MongoDB MISS vs Redis HIT reads."""

from __future__ import annotations

import asyncio
import statistics
import time
import uuid

import httpx

PRODUCT_URL = "http://127.0.0.1:8002"


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(round((pct / 100) * (len(ordered) - 1))))
    return ordered[idx]


async def main() -> None:
    sku = f"PERF-{uuid.uuid4().hex[:6].upper()}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(
            f"{PRODUCT_URL}/api/v1/products",
            json={
                "sku": sku,
                "name": "Benchmark Item",
                "category": "bench",
                "price": 19.99,
                "stock": 100,
            },
        )
        r.raise_for_status()
        try:
            # Cold read (cache MISS -> MongoDB + write to Redis)
            t0 = time.perf_counter()
            miss = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
            miss_ms = (time.perf_counter() - t0) * 1000
            assert miss.headers.get("X-Cache") == "MISS"

            # 30 warm reads (cache HIT -> Redis)
            hit_times: list[float] = []
            for _ in range(30):
                t0 = time.perf_counter()
                hit = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
                hit_times.append((time.perf_counter() - t0) * 1000)
                assert hit.headers.get("X-Cache") == "HIT"

            print(f"MISS (MongoDB): {miss_ms:.2f} ms")
            print(
                f"HIT  (Redis, n=30): avg={statistics.mean(hit_times):.2f} ms, "
                f"p50={percentile(hit_times, 50):.2f} ms, "
                f"p95={percentile(hit_times, 95):.2f} ms"
            )
        finally:
            await client.delete(f"{PRODUCT_URL}/api/v1/products/{sku}")


if __name__ == "__main__":
    asyncio.run(main())
