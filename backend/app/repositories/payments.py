from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Payment, PaymentEvent


async def get_payment(session: AsyncSession, payment_id: UUID) -> Payment | None:
    result = await session.execute(
        select(Payment)
        .options(selectinload(Payment.events), selectinload(Payment.order))
        .where(Payment.id == payment_id)
    )
    return result.scalar_one_or_none()


async def get_payment_by_idempotency_key(
    session: AsyncSession, idempotency_key: str
) -> Payment | None:
    result = await session.execute(
        select(Payment).where(Payment.idempotency_key == idempotency_key)
    )
    return result.scalar_one_or_none()


async def get_payment_by_gateway_id(
    session: AsyncSession, gateway_payment_id: str
) -> Payment | None:
    result = await session.execute(
        select(Payment)
        .options(selectinload(Payment.order))
        .where(Payment.gateway_payment_id == gateway_payment_id)
    )
    return result.scalar_one_or_none()


async def get_event_by_key(session: AsyncSession, event_key: str) -> PaymentEvent | None:
    result = await session.execute(select(PaymentEvent).where(PaymentEvent.event_key == event_key))
    return result.scalar_one_or_none()


async def list_recent_payments(session: AsyncSession, limit: int = 8) -> list[Payment]:
    result = await session.execute(
        select(Payment).order_by(Payment.created_at.desc()).limit(limit)
    )
    return list(result.scalars().all())
