"""Request and response schemas for orders, items, and history."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class OrderItemCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=64)
    quantity: int = Field(gt=0, le=1000)


class CreateOrderRequest(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1, max_length=50)


class UpdateOrderStatusRequest(BaseModel):
    status: Literal["pending", "confirmed", "shipped", "delivered", "cancelled"]
    reason: str = Field(default="", max_length=255)


class CancelOrderRequest(BaseModel):
    reason: str = Field(default="Cancelled by user", max_length=255)


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_sku: str
    product_name: str
    quantity: int
    unit_price: Decimal


class OrderStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_status: str | None
    to_status: str
    changed_by: int
    reason: str
    created_at: datetime


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: str
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemResponse]
    history: list[OrderStatusHistoryResponse]
