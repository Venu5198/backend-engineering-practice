"""Request and response schemas for products and inventory."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(default="", max_length=1000)
    category: str = Field(min_length=2, max_length=80)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    attributes: dict[str, Any] | None = None
    tags: list[str] | None = None


class StockAdjustRequest(BaseModel):
    quantity: int = Field(gt=0, le=10000)
    reference: str | None = Field(default=None, max_length=120)


class ProductResponse(BaseModel):
    id: str
    sku: str
    name: str
    description: str
    category: str
    price: float
    stock: int
    attributes: dict[str, Any]
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class ProductListResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    page_size: int


class CategorySummary(BaseModel):
    category: str
    product_count: int
    total_units: int
    inventory_value: float
