from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class OrderItemCreate(BaseModel):
    product_id: UUID
    quantity: int = Field(..., ge=1, le=100)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(..., min_length=1, max_length=20)

    @field_validator("items")
    @classmethod
    def validate_unique_products(cls, items: list[OrderItemCreate]) -> list[OrderItemCreate]:
        product_ids = [item.product_id for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Cada produto deve aparecer apenas uma vez no pedido.")
        return items


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    product_name: str
    quantity: int
    unit_price: Decimal = Field(..., max_digits=12, decimal_places=2)
    subtotal: Decimal = Field(..., max_digits=12, decimal_places=2)


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    total_amount: Decimal = Field(..., max_digits=12, decimal_places=2)
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemRead]
