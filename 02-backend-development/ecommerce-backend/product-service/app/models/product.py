from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=500)
    sku: str = Field(min_length=3, max_length=50)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


class ProductUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)


class StockUpdate(BaseModel):
    quantity_change: int = Field(
        description="Positive value adds stock; negative value removes stock",
        allow_inf_nan=False
    )

    model_config = ConfigDict(extra="forbid")


class StockReservation(BaseModel):
    quantity: int = Field(gt=0)


class ProductResponse(BaseModel):
    id: str
    name: str
    description: str
    sku: str
    price: float
    stock: int
    available: bool
    created_at: datetime
    updated_at: datetime