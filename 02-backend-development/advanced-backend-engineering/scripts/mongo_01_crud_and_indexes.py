"""Stages 6-7: MongoDB Async API fundamentals, CRUD, filtering, pagination, and indexes."""

from __future__ import annotations

import asyncio
import os
from datetime import UTC, datetime
from pathlib import Path

from dotenv import load_dotenv
from pymongo import ASCENDING, DESCENDING, AsyncMongoClient
from pymongo.errors import DuplicateKeyError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def build_mongo_uri() -> str:
    user = os.getenv("MONGO_ROOT_USERNAME", "")
    pwd = os.getenv("MONGO_ROOT_PASSWORD", "")
    host = os.getenv("MONGO_HOST", "127.0.0.1")
    port = os.getenv("MONGO_PORT", "27018")
    return f"mongodb://{user}:{pwd}@{host}:{port}/?authSource=admin"


async def main() -> None:
    # Connection pooling configured explicitly on the async client.
    client = AsyncMongoClient(
        build_mongo_uri(),
        maxPoolSize=20,
        minPoolSize=2,
        serverSelectionTimeoutMS=5000,
    )
    try:
        await client.admin.command("ping")
        print("1. PING -> ok")

        db = client["lab_mongo_db"]
        col = db["products"]
        await col.drop()

        # Single unique index + compound index for category/price filtering & sorting.
        await col.create_index([("sku", ASCENDING)], unique=True, name="uq_sku")
        await col.create_index(
            [("category", ASCENDING), ("price", DESCENDING)],
            name="idx_category_price",
        )
        print(f"2. INDEXES -> {sorted(await col.index_information())}")

        # Embedded attributes demonstrate document modeling (no JOINs needed for specs).
        now = datetime.now(UTC)
        docs = [
            {
                "sku": "KB-001",
                "name": "Mechanical Keyboard",
                "category": "peripherals",
                "price": 99.99,
                "stock": 10,
                "specs": {"switch": "brown", "layout": "TKL"},
                "tags": ["keyboard", "wired"],
                "created_at": now,
            },
            {
                "sku": "MS-001",
                "name": "Wireless Mouse",
                "category": "peripherals",
                "price": 59.99,
                "stock": 25,
                "specs": {"dpi": 16000, "wireless": True},
                "tags": ["mouse", "wireless"],
                "created_at": now,
            },
            {
                "sku": "MN-001",
                "name": "27in 4K Monitor",
                "category": "displays",
                "price": 349.00,
                "stock": 5,
                "specs": {"size_in": 27, "panel": "IPS"},
                "tags": ["monitor", "4k"],
                "created_at": now,
            },
        ]
        result = await col.insert_many(docs)
        print(f"3. INSERT_MANY -> {len(result.inserted_ids)} docs")

        # Duplicate key error handling.
        try:
            await col.insert_one({**docs[0]})
        except DuplicateKeyError:
            print("4. DUPLICATE_KEY -> caught as expected for sku=KB-001")

        # Filtering, sorting, projection, and pagination (page 1, size 2).
        cursor = (
            col.find({"category": "peripherals"}, {"_id": 0, "sku": 1, "price": 1})
            .sort("price", DESCENDING)
            .skip(0)
            .limit(2)
        )
        page = await cursor.to_list(length=2)
        print(f"5. FILTER+SORT+PAGE -> {page}")

        # Explain plan verifies compound index usage (IXSCAN vs COLLSCAN).
        explain = await db.command(
            "explain",
            {
                "find": "products",
                "filter": {"category": "peripherals"},
                "sort": {"price": -1},
            },
            verbosity="executionStats",
        )
        winning_stage = explain["queryPlanner"]["winningPlan"]
        print(f"6. EXPLAIN winningPlan -> {winning_stage}")

        await col.drop()
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
