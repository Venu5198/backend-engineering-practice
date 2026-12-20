from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class OrderItem(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: str = Field(min_length=5, max_length=150)
    items: list[OrderItem] = Field(min_length=1)


class OrderResponse(BaseModel):
    id: str
    customer_name: str
    customer_email: str
    items: list[dict]
    total_amount: float
    status: str
    created_at: datetime
    updated_at: datetime