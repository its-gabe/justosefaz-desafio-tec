from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CustomerDetails(BaseModel):
    name: str | None = Field(default=None, max_length=128)
    email: str | None = Field(default=None, max_length=254)
    phone: str | None = Field(default=None, max_length=32)

    @field_validator("email")
    @classmethod
    def validate_email(cls, email: str | None) -> str | None:
        if email is not None and ("@" not in email or email.startswith("@") or email.endswith("@")):
            raise ValueError("Informe um e-mail válido.")
        return email


class PaymentCreate(BaseModel):
    order_id: UUID
    method: str | None = Field(default=None, max_length=32)
    buyer_id: str | None = Field(default=None, max_length=128)
    customer: CustomerDetails = Field(default_factory=CustomerDetails)

    @field_validator("method", "buyer_id")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class PaymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_id: UUID
    gateway: str
    gateway_payment_id: str | None
    amount: Decimal = Field(..., max_digits=12, decimal_places=2)
    method: str
    status: str
    external_status: str | None
    checkout_url: str | None
    created_at: datetime
    updated_at: datetime


class PaymentListItem(PaymentRead):
    pass
