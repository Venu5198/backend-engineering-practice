"""Order orchestration with Saga compensation, Redis cache, counters, and event queue."""

from __future__ import annotations

import json
import uuid
from decimal import Decimal
from typing import Any

import structlog
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.product_client import ProductClient
from app.config import Settings
from app.models.order import Order
from app.repositories.order_repository import OrderRepository
from app.schemas.order import OrderItemCreate, OrderResponse
from shared.errors import BadRequestError, ForbiddenError, NotFoundError
from shared.redis_helpers import delete_cached_keys, get_cached_json, set_cached_json

logger = structlog.get_logger(__name__)

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


class OrderService:
    def __init__(
        self,
        *,
        session: AsyncSession,
        redis: Redis | None,
        product_client: ProductClient,
        settings: Settings,
    ) -> None:
        self._session = session
        self._repo = OrderRepository(session)
        self._redis = redis
        self._products = product_client
        self._settings = settings

    def _cache_key(self, order_id: int) -> str:
        return f"cache:order:{order_id}"

    async def _compensate_reservations(
        self, reserved: list[tuple[str, int]], reference: str
    ) -> None:
        """Best-effort rollback of MongoDB inventory reservations via Product Service."""
        for sku, qty in reversed(reserved):
            try:
                await self._products.restore_stock(sku, qty, reference=f"compensate:{reference}")
                logger.info("saga_stock_compensated", sku=sku, quantity=qty, reference=reference)
            except Exception as exc:
                logger.error(
                    "saga_compensation_failed",
                    sku=sku,
                    quantity=qty,
                    reference=reference,
                    error=str(exc),
                )

    async def _emit_order_event(self, event_name: str, order: dict[str, Any]) -> None:
        if self._redis is None:
            return
        try:
            await self._redis.incr(f"metrics:orders:{event_name}")
            payload = {"event": event_name, "order_id": order["id"], "user_id": order["user_id"]}
            await self._redis.rpush("queue:order_events", json.dumps(payload))
        except RedisError:
            return

    async def create_order(self, *, user_id: int, items: list[OrderItemCreate]) -> OrderResponse:
        # Collapse duplicate SKUs in one order request so reserve/restore is deterministic.
        merged_qty: dict[str, int] = {}
        for item in items:
            sku = item.sku.upper()
            merged_qty[sku] = merged_qty.get(sku, 0) + item.quantity

        reference = f"ord-{uuid.uuid4().hex[:12]}"
        reserved: list[tuple[str, int]] = []
        enriched_items: list[dict[str, Any]] = []
        total = Decimal("0.00")

        try:
            # Step 1: fetch authoritative price/name & atomically reserve inventory per SKU.
            for sku, qty in merged_qty.items():
                product = await self._products.get_product(sku)
                await self._products.reserve_stock(sku, qty, reference=reference)
                reserved.append((sku, qty))
                unit_price = Decimal(str(product["price"])).quantize(Decimal("0.01"))
                total += unit_price * qty
                enriched_items.append(
                    {
                        "sku": sku,
                        "name": product["name"],
                        "quantity": qty,
                        "unit_price": unit_price,
                    }
                )
        except Exception:
            # Step 2 (Saga compensation): restore everything reserved so far.
            if reserved:
                await self._compensate_reservations(reserved, reference)
            raise

        # Step 3: persist order atomically inside a single PostgreSQL transaction.
        try:
            order = await self._repo.create_order(
                user_id=user_id,
                items=enriched_items,
                total_amount=total,
                status="confirmed",
            )
            await self._session.commit()
        except Exception:
            await self._session.rollback()
            await self._compensate_reservations(reserved, reference)
            raise

        response = OrderResponse.model_validate(order)
        serialized = response.model_dump(mode="json")
        await set_cached_json(
            self._redis,
            self._cache_key(order.id),
            serialized,
            self._settings.order_cache_ttl_seconds,
        )
        await self._emit_order_event("created", serialized)
        return response

    def _assert_can_view(self, order_user_id: int, actor_id: int, actor_role: str) -> None:
        if actor_role != "admin" and order_user_id != actor_id:
            raise ForbiddenError("You can only view your own orders.")

    async def get_order(
        self, *, order_id: int, actor_id: int, actor_role: str
    ) -> tuple[OrderResponse, str]:
        cached = await get_cached_json(self._redis, self._cache_key(order_id))
        if cached is not None:
            self._assert_can_view(int(cached["user_id"]), actor_id, actor_role)
            return OrderResponse.model_validate(cached), "HIT"

        order = await self._repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found.")
        self._assert_can_view(order.user_id, actor_id, actor_role)

        response = OrderResponse.model_validate(order)
        await set_cached_json(
            self._redis,
            self._cache_key(order.id),
            response.model_dump(mode="json"),
            self._settings.order_cache_ttl_seconds,
        )
        return response, "MISS"

    async def list_orders(
        self, *, actor_id: int, actor_role: str, limit: int = 50, offset: int = 0
    ) -> list[OrderResponse]:
        if actor_role == "admin":
            orders = await self._repo.list_all(limit=limit, offset=offset)
        else:
            orders = await self._repo.list_for_user(actor_id, limit=limit, offset=offset)
        return [OrderResponse.model_validate(o) for o in orders]

    async def update_status(
        self,
        *,
        order_id: int,
        new_status: str,
        actor_id: int,
        reason: str,
    ) -> OrderResponse:
        order = await self._repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found.")
        allowed = ALLOWED_TRANSITIONS.get(order.status, set())
        if new_status not in allowed:
            raise BadRequestError(
                f"Cannot transition order from '{order.status}' to '{new_status}'."
            )
        if new_status == "cancelled":
            return await self._cancel_order_instance(order, actor_id=actor_id, reason=reason)

        updated = await self._repo.add_status_change(
            order=order, to_status=new_status, changed_by=actor_id, reason=reason
        )
        await self._session.commit()
        await delete_cached_keys(self._redis, self._cache_key(order_id))
        return OrderResponse.model_validate(updated)

    async def cancel_order(
        self, *, order_id: int, actor_id: int, actor_role: str, reason: str
    ) -> OrderResponse:
        order = await self._repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found.")
        self._assert_can_view(order.user_id, actor_id, actor_role)
        if "cancelled" not in ALLOWED_TRANSITIONS.get(order.status, set()):
            raise BadRequestError(f"Order in status '{order.status}' cannot be cancelled.")
        return await self._cancel_order_instance(order, actor_id=actor_id, reason=reason)

    async def _cancel_order_instance(
        self, order: Order, *, actor_id: int, reason: str
    ) -> OrderResponse:
        items_to_restore = [(item.product_sku, item.quantity) for item in order.items]
        updated = await self._repo.add_status_change(
            order=order, to_status="cancelled", changed_by=actor_id, reason=reason
        )
        await self._session.commit()

        # Restore reserved inventory in MongoDB via Product Service.
        await self._compensate_reservations(items_to_restore, f"cancel-order-{order.id}")
        await delete_cached_keys(self._redis, self._cache_key(order.id))
        response = OrderResponse.model_validate(updated)
        await self._emit_order_event("cancelled", response.model_dump(mode="json"))
        return response
