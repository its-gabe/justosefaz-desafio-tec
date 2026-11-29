from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.models import Payment, PaymentStatus
from app.repositories import list_recent_payments
from app.schemas.dashboard import DashboardPayment, DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(
    session: AsyncSession = Depends(get_db_session),
) -> DashboardSummary:
    total_transactions = int(
        (await session.scalar(select(func.count(Payment.id)))) or 0
    )
    approved_transactions = int(
        (
            await session.scalar(
                select(func.count(Payment.id)).where(
                    Payment.status == PaymentStatus.APPROVED.value
                )
            )
        )
        or 0
    )
    pending_transactions = int(
        (
            await session.scalar(
                select(func.count(Payment.id)).where(
                    Payment.status == PaymentStatus.PENDING.value
                )
            )
        )
        or 0
    )
    approved_amount = (
        await session.scalar(
            select(func.coalesce(func.sum(Payment.amount), 0)).where(
                Payment.status == PaymentStatus.APPROVED.value
            )
        )
        or Decimal("0.00")
    )
    approval_rate = (
        (Decimal(approved_transactions) / Decimal(total_transactions) * Decimal(100))
        if total_transactions
        else Decimal("0.00")
    ).quantize(Decimal("0.01"))
    recent_payments = await list_recent_payments(session)

    return DashboardSummary(
        total_transactions=total_transactions,
        approved_transactions=approved_transactions,
        pending_transactions=pending_transactions,
        approved_amount=approved_amount,
        approval_rate=approval_rate,
        recent_payments=[
            DashboardPayment(
                id=payment.id,
                order_id=payment.order_id,
                amount=payment.amount,
                method=payment.method,
                status=payment.status,
            )
            for payment in recent_payments
        ],
    )
