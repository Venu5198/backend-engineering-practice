"""Order creation, retrieval, listing, status update, and cancellation routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.product_client import ProductClient
from app.config import Settings, get_settings
from app.dependencies import (
    Actor,
    get_current_actor,
    get_db,
    get_product_client,
    get_redis,
    require_admin,
)
from app.schemas.order import (
    CancelOrderRequest,
    CreateOrderRequest,
    OrderResponse,
    UpdateOrderStatusRequest,
)
from app.services.order_service import OrderService

router = APIRouter(prefix="/api/v1/orders", tags=["orders"])


def _order_service(
    session: AsyncSession = Depends(get_db),
    redis: Redis | None = Depends(get_redis),
    product_client: ProductClient = Depends(get_product_client),
    settings: Settings = Depends(get_settings),
) -> OrderService:
    return OrderService(
        session=session,
        redis=redis,
        product_client=product_client,
        settings=settings,
    )


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: CreateOrderRequest,
    actor: Actor = Depends(get_current_actor),
    service: OrderService = Depends(_order_service),
) -> OrderResponse:
    return await service.create_order(user_id=actor.user_id, items=payload.items)


@router.get("", response_model=list[OrderResponse])
async def list_orders(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    actor: Actor = Depends(get_current_actor),
    service: OrderService = Depends(_order_service),
) -> list[OrderResponse]:
    return await service.list_orders(
        actor_id=actor.user_id,
        actor_role=actor.role,
        limit=limit,
        offset=offset,
    )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    response: Response,
    actor: Actor = Depends(get_current_actor),
    service: OrderService = Depends(_order_service),
) -> OrderResponse:
    order, cache_status = await service.get_order(
        order_id=order_id, actor_id=actor.user_id, actor_role=actor.role
    )
    response.headers["X-Cache"] = cache_status
    return order


@router.patch("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    payload: UpdateOrderStatusRequest,
    admin: Actor = Depends(require_admin),
    service: OrderService = Depends(_order_service),
) -> OrderResponse:
    return await service.update_status(
        order_id=order_id,
        new_status=payload.status,
        actor_id=admin.user_id,
        reason=payload.reason,
    )


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: int,
    payload: CancelOrderRequest,
    actor: Actor = Depends(get_current_actor),
    service: OrderService = Depends(_order_service),
) -> OrderResponse:
    return await service.cancel_order(
        order_id=order_id,
        actor_id=actor.user_id,
        actor_role=actor.role,
        reason=payload.reason,
    )
