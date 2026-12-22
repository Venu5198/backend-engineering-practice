"""Product business logic with Redis cache-aside, invalidation, and atomic stock."""

from __future__ import annotations

from typing import Any

from pymongo.asynchronous.collection import AsyncCollection
from pymongo.errors import DuplicateKeyError
from redis.asyncio import Redis

from app.config import Settings
from app.repositories.product_repository import ProductRepository
from shared.errors import ConflictError, InsufficientStockError, NotFoundError
from shared.redis_helpers import delete_cached_keys, get_cached_json, set_cached_json


class ProductService:
    def __init__(
        self,
        collection: AsyncCollection,
        redis: Redis | None,
        settings: Settings,
    ) -> None:
        self._repo = ProductRepository(collection)
        self._redis = redis
        self._settings = settings

    def _cache_key(self, sku: str) -> str:
        return f"cache:product:{sku.upper()}"

    async def create_product(self, data: dict[str, Any]) -> dict[str, Any]:
        try:
            product = await self._repo.create(data)
        except DuplicateKeyError as exc:
            sku_upper = data["sku"].upper()
            raise ConflictError(f"Product with SKU '{sku_upper}' already exists.") from exc
        return product

    async def get_product(self, sku: str) -> tuple[dict[str, Any], str]:
        """Return (product, cache_status) using Redis cache-aside pattern."""
        key = self._cache_key(sku)
        cached = await get_cached_json(self._redis, key)
        if cached is not None:
            return cached, "HIT"

        product = await self._repo.get_by_sku(sku)
        if product is None:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")

        await set_cached_json(
            self._redis, key, product, self._settings.product_cache_ttl_seconds
        )
        return product, "MISS"

    async def list_products(self, **filters: Any) -> tuple[list[dict[str, Any]], int]:
        return await self._repo.list_products(**filters)

    async def update_product(self, sku: str, updates: dict[str, Any]) -> dict[str, Any]:
        product = await self._repo.update_by_sku(sku, updates)
        if product is None:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")
        await delete_cached_keys(self._redis, self._cache_key(sku))
        return product

    async def delete_product(self, sku: str) -> None:
        deleted = await self._repo.delete_by_sku(sku)
        if not deleted:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")
        await delete_cached_keys(self._redis, self._cache_key(sku))

    async def reserve_stock(self, sku: str, quantity: int) -> dict[str, Any]:
        """Atomically reserve stock and invalidate cached product snapshot."""
        existing = await self._repo.get_by_sku(sku)
        if existing is None:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")

        updated = await self._repo.reserve_stock(sku, quantity)
        if updated is None:
            raise InsufficientStockError(
                f"Insufficient stock for SKU '{sku.upper()}'.",
                details={"available": existing["stock"], "requested": quantity},
            )
        await delete_cached_keys(self._redis, self._cache_key(sku))
        return updated

    async def restore_stock(self, sku: str, quantity: int) -> dict[str, Any]:
        """Compensating action to restore reserved stock and invalidate cache."""
        updated = await self._repo.restore_stock(sku, quantity)
        if updated is None:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")
        await delete_cached_keys(self._redis, self._cache_key(sku))
        return updated

    async def category_summary(self) -> list[dict[str, Any]]:
        return await self._repo.category_summary()
