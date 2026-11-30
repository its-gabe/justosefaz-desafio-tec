from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Protocol
from uuid import UUID


class PaymentGatewayError(Exception):
    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable


PAYMENT_STATUS_MAP = {
    "PENDING": "pending",
    "INITIAL": "pending",
    "PROCESSING": "pending",
    "APPROVED": "approved",
    "SUCCESS": "approved",
    "DECLINED": "rejected",
    "REJECTED": "rejected",
    "REFUSED": "rejected",
    "REFUSE_FAILED": "rejected",
    "FAILED": "failed",
    "CANCEL": "cancelled",
    "CANCELED": "cancelled",
    "CANCELLED": "cancelled",
    "EXPIRED": "expired",
}


def map_payment_status(external_status: str | None) -> str:
    if external_status is None:
        return "pending"
    try:
        return PAYMENT_STATUS_MAP[external_status.upper()]
    except KeyError as exc:
        raise PaymentGatewayError(
            f"Status de pagamento não mapeado: {external_status}",
            retryable=False,
        ) from exc


@dataclass(frozen=True)
class GatewayCustomer:
    name: str | None = None
    email: str | None = None
    phone: str | None = None


@dataclass(frozen=True)
class PaymentGatewayRequest:
    payment_id: UUID
    order_id: UUID
    amount: Decimal
    method: str | None
    buyer_id: str
    customer: GatewayCustomer


@dataclass(frozen=True)
class GatewayPaymentResult:
    external_id: str
    external_status: str | None
    checkout_url: str | None = None
    response: dict[str, Any] = field(default_factory=dict)


class PaymentGateway(Protocol):
    async def create_checkout(self, request: PaymentGatewayRequest) -> GatewayPaymentResult:
        ...

    async def query_payment(
        self,
        *,
        external_id: str | None = None,
        merchant_reference: str | None = None,
    ) -> GatewayPaymentResult:
        ...

    async def approve_payment(self, external_id: str) -> GatewayPaymentResult:
        ...
