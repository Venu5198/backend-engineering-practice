"""MongoDB repository encapsulating CRUD, search, aggregation, and atomic stock updates."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pymongo import ASCENDING, DESCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection


def _serialize(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(doc["_id"]),
        "sku": doc["sku"],
        "name": doc["name"],
        "description": doc.get("description", ""),
        "category": doc["category"],
        "price": float(doc["price"]),
        "stock": int(doc["stock"]),
        "attributes": doc.get("attributes", {}),
        "tags": doc.get("tags", []),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


class ProductRepository:
    def __init__(self, collection: AsyncCollection) -> None:
        self._col = collection

    async def create(self, data: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC)
        doc = {
            **data,
            "sku": data["sku"].upper(),
            "category": data["category"].lower(),
            "created_at": now,
            "updated_at": now,
        }
        result = await self._col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return _serialize(doc)

    async def get_by_sku(self, sku: str) -> dict[str, Any] | None:
        doc = await self._col.find_one({"sku": sku.upper()})
        return _serialize(doc) if doc is not None else None

    async def list_products(
        self,
        *,
        category: str | None = None,
        search: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict[str, Any]], int]:
        query: dict[str, Any] = {}
        if category:
            query["category"] = category.lower()
        if search:
            query["$text"] = {"$search": search}
        if min_price is not None or max_price is not None:
            price_filter: dict[str, float] = {}
            if min_price is not None:
                price_filter["$gte"] = min_price
            if max_price is not None:
                price_filter["$lte"] = max_price
            query["price"] = price_filter

        direction = DESCENDING if sort_order.lower() == "desc" else ASCENDING
        allowed_sort = {"price", "stock", "name", "created_at"}
        field = sort_by if sort_by in allowed_sort else "created_at"

        total = await self._col.count_documents(query)
        cursor = (
            self._col.find(query)
            .sort(field, direction)
            .skip((page - 1) * page_size)
            .limit(page_size)
        )
        docs = await cursor.to_list(length=page_size)
        return [_serialize(d) for d in docs], total

    async def update_by_sku(self, sku: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        clean = {k: v for k, v in updates.items() if v is not None}
        if "category" in clean:
            clean["category"] = clean["category"].lower()
        clean["updated_at"] = datetime.now(UTC)
        doc = await self._col.find_one_and_update(
            {"sku": sku.upper()},
            {"$set": clean},
            return_document=ReturnDocument.AFTER,
        )
        return _serialize(doc) if doc is not None else None

    async def delete_by_sku(self, sku: str) -> bool:
        result = await self._col.delete_one({"sku": sku.upper()})
        return result.deleted_count > 0

    async def reserve_stock(self, sku: str, quantity: int) -> dict[str, Any] | None:
        """Atomic conditional decrement: fails cleanly if stock < quantity."""
        doc = await self._col.find_one_and_update(
            {"sku": sku.upper(), "stock": {"$gte": quantity}},
            {
                "$inc": {"stock": -quantity},
                "$set": {"updated_at": datetime.now(UTC)},
            },
            return_document=ReturnDocument.AFTER,
        )
        return _serialize(doc) if doc is not None else None

    async def restore_stock(self, sku: str, quantity: int) -> dict[str, Any] | None:
        """Atomic increment used by Order Service Saga compensation / cancellation."""
        doc = await self._col.find_one_and_update(
            {"sku": sku.upper()},
            {
                "$inc": {"stock": quantity},
                "$set": {"updated_at": datetime.now(UTC)},
            },
            return_document=ReturnDocument.AFTER,
        )
        return _serialize(doc) if doc is not None else None

    async def category_summary(self) -> list[dict[str, Any]]:
        pipeline = [
            {
                "$group": {
                    "_id": "$category",
                    "product_count": {"$sum": 1},
                    "total_units": {"$sum": "$stock"},
                    "inventory_value": {
                        "$sum": {"$multiply": ["$price", "$stock"]}
                    },
                }
            },
            {"$sort": {"inventory_value": -1}},
            {
                "$project": {
                    "_id": 0,
                    "category": "$_id",
                    "product_count": 1,
                    "total_units": 1,
                    "inventory_value": {"$round": ["$inventory_value", 2]},
                }
            },
        ]
        cursor = await self._col.aggregate(pipeline)
        return await cursor.to_list(length=100)
