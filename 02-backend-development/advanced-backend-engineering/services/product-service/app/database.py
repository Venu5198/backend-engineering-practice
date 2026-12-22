"""PyMongo Async API connection management, indexes, and health check."""

from __future__ import annotations

from pymongo import ASCENDING, DESCENDING, TEXT, AsyncMongoClient
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.errors import PyMongoError


def create_mongo_client(mongo_uri: str) -> AsyncMongoClient:
    return AsyncMongoClient(
        mongo_uri,
        maxPoolSize=25,
        minPoolSize=2,
        serverSelectionTimeoutMS=5000,
    )


async def ensure_indexes(collection: AsyncCollection) -> None:
    await collection.create_index([("sku", ASCENDING)], unique=True, name="uq_products_sku")
    await collection.create_index(
        [("category", ASCENDING), ("price", DESCENDING)],
        name="idx_products_category_price",
    )
    await collection.create_index(
        [("name", TEXT), ("description", TEXT)],
        name="idx_products_text_search",
    )


async def check_mongo_health(client: AsyncMongoClient | None) -> bool:
    if client is None:
        return False
    try:
        await client.admin.command("ping")
        return True
    except PyMongoError:
        return False
