from __future__ import annotations

import hashlib
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.gateways import PaymentGatewayError, map_pagsmile_status
from app.models import PaymentEvent
from app.repositories import (
    get_event_by_key,
    get_payment,
    get_payment_by_gateway_id,
)
from app.schemas.payment import PaymentRead
from app.services.errors import PaymentNotFoundError
from app.services.payments import apply_payment_status, sanitize_webhook_payload


async def process_pagsmile_webhook(
    session: AsyncSession,
    *,
    raw_body: bytes,
    payload: dict[str, Any],
) -> tuple[PaymentRead, bool]:
    trade_no = _as_string(payload.get("trade_no"))
    out_trade_no = _as_string(payload.get("out_trade_no"))
    payment = await get_payment_by_gateway_id(session, trade_no) if trade_no else None
    if payment is None and out_trade_no:
        try:
            payment = await get_payment(session, UUID(out_trade_no))
        except ValueError:
            payment = None
    if payment is None:
        raise PaymentNotFoundError("Pagamento correspondente ao webhook não encontrado.")

    external_status = _as_string(payload.get("trade_status"))
    if not external_status:
        raise PaymentGatewayError("Webhook sem trade_status.")

    event_key = hashlib.sha256(raw_body).hexdigest()
    if await get_event_by_key(session, event_key) is not None:
        return PaymentRead.model_validate(payment), True

    new_status = map_pagsmile_status(external_status)
    previous_status = payment.status
    payment.external_status = external_status
    apply_payment_status(payment, new_status)

    session.add(
        PaymentEvent(
            payment=payment,
            source="WEBHOOK",
            event_type="payment.notification",
            previous_status=previous_status,
            new_status=payment.status,
            external_status=external_status,
            event_key=event_key,
            payload=sanitize_webhook_payload(payload),
        )
    )
    await session.commit()
    await session.refresh(payment)
    return PaymentRead.model_validate(payment), False


def _as_string(value: Any) -> str | None:
    if value is None:
        return None
    normalized = str(value).strip()
    return normalized or None
