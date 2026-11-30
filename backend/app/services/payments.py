from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.gateways import (
    GatewayCustomer,
    PaymentGateway,
    PaymentGatewayError,
    PaymentGatewayRequest,
    map_payment_status,
)
from app.models import OrderStatus, Payment, PaymentEvent, PaymentStatus
from app.repositories import (
    get_order_for_payment,
    get_payment,
    get_payment_by_idempotency_key,
)
from app.schemas.payment import PaymentCreate, PaymentRead
from app.services.errors import (
    OrderNotFoundError,
    PaymentConflictError,
    PaymentNotFoundError,
)

TERMINAL_PAYMENT_STATUSES = {
    PaymentStatus.APPROVED.value,
    PaymentStatus.REJECTED.value,
    PaymentStatus.CANCELLED.value,
    PaymentStatus.EXPIRED.value,
    PaymentStatus.FAILED.value,
}


def serialize_payment(payment: Payment) -> PaymentRead:
    return PaymentRead.model_validate(payment)


def apply_payment_status(payment: Payment, new_status: str) -> bool:
    """Apply monotonic payment transitions and return whether the value changed."""
    current_status = payment.status
    if current_status == new_status:
        return False
    if current_status == PaymentStatus.APPROVED.value:
        return False
    if current_status in TERMINAL_PAYMENT_STATUSES and not (
        current_status == PaymentStatus.FAILED.value
        and new_status == PaymentStatus.APPROVED.value
    ):
        return False

    payment.status = new_status
    if new_status == PaymentStatus.APPROVED.value:
        payment.order.status = OrderStatus.PAID.value
    return True


async def create_payment(
    session: AsyncSession,
    gateway: PaymentGateway,
    data: PaymentCreate,
    idempotency_key: str,
) -> tuple[PaymentRead, bool]:
    existing_payment = await get_payment_by_idempotency_key(session, idempotency_key)
    if existing_payment is not None:
        if existing_payment.order_id != data.order_id:
            raise PaymentConflictError(
                "A chave de idempotência já foi usada em outro pedido."
            )
        return serialize_payment(existing_payment), False

    order = await get_order_for_payment(session, data.order_id)
    if order is None:
        raise OrderNotFoundError("Pedido não encontrado.")
    if order.status == OrderStatus.CANCELLED.value:
        raise PaymentConflictError("Não é possível pagar um pedido cancelado.")

    payment = Payment(
        order=order,
        amount=order.total_amount,
        method=data.method or "checkout",
        idempotency_key=idempotency_key,
    )
    session.add(payment)
    await session.flush()

    request = PaymentGatewayRequest(
        payment_id=payment.id,
        order_id=order.id,
        amount=order.total_amount,
        method=data.method,
        buyer_id=data.buyer_id or f"payflow-{order.id}",
        customer=GatewayCustomer(
            name=data.customer.name,
            email=data.customer.email,
            phone=data.customer.phone,
        ),
    )

    try:
        result = await gateway.create_checkout(request)
        payment.gateway_payment_id = result.external_id
        payment.external_status = result.external_status
        payment.checkout_url = result.checkout_url
        apply_payment_status(payment, map_payment_status(result.external_status))
    except PaymentGatewayError:
        payment.status = PaymentStatus.FAILED.value
        session.add(
            PaymentEvent(
                payment=payment,
                source="API",
                event_type="payment.create_failed",
                previous_status=PaymentStatus.PENDING.value,
                new_status=PaymentStatus.FAILED.value,
                payload={"result": "gateway_error"},
                event_key=f"api-failed:{payment.id}",
            )
        )
        await session.commit()
        raise

    session.add(
        PaymentEvent(
            payment=payment,
            source="API",
            event_type="payment.created",
            previous_status=None,
            new_status=payment.status,
            external_status=payment.external_status,
            payload=result.response,
            event_key=f"api-created:{payment.id}",
        )
    )
    await session.commit()
    persisted_payment = await get_payment(session, payment.id)
    if persisted_payment is None:
        raise PaymentNotFoundError("Não foi possível recuperar o pagamento criado.")
    return serialize_payment(persisted_payment), True


async def find_payment(session: AsyncSession, payment_id: UUID) -> PaymentRead:
    payment = await get_payment(session, payment_id)
    if payment is None:
        raise PaymentNotFoundError("Pagamento não encontrado.")
    return serialize_payment(payment)


async def sync_payment(
    session: AsyncSession,
    gateway: PaymentGateway,
    payment_id: UUID,
) -> PaymentRead:
    payment = await get_payment(session, payment_id)
    if payment is None:
        raise PaymentNotFoundError("Pagamento não encontrado.")
    if payment.gateway_payment_id:
        result = await gateway.query_payment(external_id=payment.gateway_payment_id)
    else:
        # The create request uses the local payment UUID as out_trade_no, so a
        # timeout can still be reconciled without creating a second attempt.
        result = await gateway.query_payment(merchant_reference=str(payment.id))
    new_status = map_payment_status(result.external_status)
    previous_status = payment.status
    if result.external_id != str(payment.id):
        payment.gateway_payment_id = result.external_id
    payment.external_status = result.external_status
    payment.checkout_url = payment.checkout_url or result.checkout_url
    apply_payment_status(payment, new_status)
    session.add(
        PaymentEvent(
            payment=payment,
            source="RECONCILIATION",
            event_type="payment.status_checked",
            previous_status=previous_status,
            new_status=payment.status,
            external_status=payment.external_status,
            payload=result.response,
        )
    )
    await session.commit()
    await session.refresh(payment)
    return serialize_payment(payment)


async def approve_payment(
    session: AsyncSession,
    gateway: PaymentGateway,
    payment_id: UUID,
) -> PaymentRead:
    payment = await get_payment(session, payment_id)
    if payment is None:
        raise PaymentNotFoundError("Pagamento não encontrado.")
    if payment.status == PaymentStatus.APPROVED.value:
        return serialize_payment(payment)
    if payment.status in {
        PaymentStatus.REJECTED.value,
        PaymentStatus.CANCELLED.value,
        PaymentStatus.EXPIRED.value,
    }:
        raise PaymentConflictError("Este pagamento não pode mais ser aprovado.")
    if not payment.gateway_payment_id:
        raise PaymentConflictError("O pagamento ainda não possui referência externa.")

    result = await gateway.approve_payment(payment.gateway_payment_id)
    new_status = map_payment_status(result.external_status)
    if new_status != PaymentStatus.APPROVED.value:
        raise PaymentGatewayError("O gateway não confirmou a aprovação do pagamento.")

    previous_status = payment.status
    apply_payment_status(payment, new_status)
    payment.external_status = result.external_status
    session.add(
        PaymentEvent(
            payment=payment,
            source="APPROVAL",
            event_type="payment.approved",
            previous_status=previous_status,
            new_status=payment.status,
            external_status=payment.external_status,
            payload=result.response,
            event_key=f"approval:{payment.id}",
        )
    )
    await session.commit()
    await session.refresh(payment)
    return serialize_payment(payment)


def sanitize_webhook_payload(payload: dict[str, Any]) -> dict[str, Any]:
    allowed_fields = {
        "trade_no",
        "out_trade_no",
        "trade_status",
        "amount",
        "method",
        "currency",
        "timestamp",
    }
    return {key: payload[key] for key in allowed_fields if key in payload}
