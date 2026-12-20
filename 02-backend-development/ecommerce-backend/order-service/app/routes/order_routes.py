
from fastapi import APIRouter, status

from app.models.order import OrderCreate, OrderResponse

from app.services.order_service import (
    create_order,
    get_all_orders,
    get_order_by_id,
    cancel_order
)


router = APIRouter(
    prefix="/orders",
    tags=["Order Management"]
)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
async def place_order(order: OrderCreate):
    return await create_order(
        order.model_dump()
    )


@router.get("", response_model=list[OrderResponse])
async def view_orders():
    return await get_all_orders()


@router.get("/{order_id}", response_model=OrderResponse)
async def view_order(order_id: str):
    return await get_order_by_id(order_id)


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_customer_order(order_id: str):
    return await cancel_order(order_id)
