"""Order repository encapsulating PostgreSQL CRUD and status history."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderItem, OrderStatusHistory


class OrderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_order(
        self,
        *,
        user_id: int,
        items: list[dict],
        total_amount: Decimal,
        status: str = "confirmed",
    ) -> Order:
        order = Order(user_id=user_id, status=status, total_amount=total_amount)
        for item in items:
            order.items.append(
                OrderItem(
                    product_sku=item["sku"],
                    product_name=item["name"],
                    quantity=item["quantity"],
                    unit_price=item["unit_price"],
                )
            )
        order.history.append(
            OrderStatusHistory(
                from_status=None,
                to_status=status,
                changed_by=user_id,
                reason="Order created and inventory reserved",
            )
        )
        self._session.add(order)
        await self._session.flush()
        await self._session.refresh(order)
        return order

    async def get_by_id(self, order_id: int) -> Order | None:
        result = await self._session.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()

    async def list_for_user(
        self, user_id: int, *, limit: int = 50, offset: int = 0
    ) -> list[Order]:
        result = await self._session.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc(), Order.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def list_all(self, *, limit: int = 50, offset: int = 0) -> list[Order]:
        result = await self._session.execute(
            select(Order)
            .order_by(Order.created_at.desc(), Order.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def add_status_change(
        self,
        *,
        order: Order,
        to_status: str,
        changed_by: int,
        reason: str,
    ) -> Order:
        prev = order.status
        order.status = to_status
        order.history.append(
            OrderStatusHistory(
                from_status=prev,
                to_status=to_status,
                changed_by=changed_by,
                reason=reason,
            )
        )
        await self._session.flush()
        await self._session.refresh(order)
        return order
