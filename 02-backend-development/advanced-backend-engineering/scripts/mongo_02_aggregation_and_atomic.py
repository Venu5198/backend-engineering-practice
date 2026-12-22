"""Stage 8: MongoDB aggregation pipeline and race-safe atomic inventory updates."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import AsyncMongoClient, ReturnDocument

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def build_mongo_uri() -> str:
    user = os.getenv("MONGO_ROOT_USERNAME", "")
    pwd = os.getenv("MONGO_ROOT_PASSWORD", "")
    host = os.getenv("MONGO_HOST", "127.0.0.1")
    port = os.getenv("MONGO_PORT", "27018")
    return f"mongodb://{user}:{pwd}@{host}:{port}/?authSource=admin"


async def try_reserve_stock(col, sku: str, qty: int) -> dict | None:
    """Atomic check-and-decrement: prevents overselling under concurrent requests."""
    return await col.find_one_and_update(
        {"sku": sku, "stock": {"$gte": qty}},
        {"$inc": {"stock": -qty}},
        return_document=ReturnDocument.AFTER,
        projection={"_id": 0, "sku": 1, "stock": 1},
    )


async def main() -> None:
    client = AsyncMongoClient(build_mongo_uri(), serverSelectionTimeoutMS=5000)
    try:
        col = client["lab_mongo_db"]["products"]
        await col.drop()
        await col.insert_many(
            [
                {"sku": "KB-001", "category": "peripherals", "price": 100.0, "stock": 5},
                {"sku": "MS-001", "category": "peripherals", "price": 50.0, "stock": 10},
                {"sku": "MN-001", "category": "displays", "price": 300.0, "stock": 4},
            ]
        )

        # Aggregation pipeline: inventory value per category.
        pipeline = [
            {"$match": {"stock": {"$gt": 0}}},
            {
                "$group": {
                    "_id": "$category",
                    "product_count": {"$sum": 1},
                    "total_units": {"$sum": "$stock"},
                    "inventory_value": {"$sum": {"$multiply": ["$price", "$stock"]}},
                }
            },
            {"$sort": {"inventory_value": -1}},
            {
                "$project": {
                    "_id": 0,
                    "category": "$_id",
                    "product_count": 1,
                    "total_units": 1,
                    "inventory_value": 1,
                }
            },
        ]
        cursor = await col.aggregate(pipeline)
        summary = await cursor.to_list(length=10)
        print(f"1. AGGREGATION -> {summary}")

        # Atomic reservation: two concurrent buyers want 3 units when only 5 exist.
        results = await asyncio.gather(
            try_reserve_stock(col, "KB-001", 3),
            try_reserve_stock(col, "KB-001", 3),
        )
        print(f"2. CONCURRENT RESERVE (stock=5, 2x qty=3) -> {results}")

        # Compensating restore (used by Order Service Saga on failure/cancel).
        restored = await col.find_one_and_update(
            {"sku": "KB-001"},
            {"$inc": {"stock": 3}},
            return_document=ReturnDocument.AFTER,
            projection={"_id": 0, "sku": 1, "stock": 1},
        )
        print(f"3. COMPENSATE RESTORE (+3) -> {restored}")

        await col.drop()
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
