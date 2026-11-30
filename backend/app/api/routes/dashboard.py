from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.models import Payment, PaymentStatus
from app.repositories import list_recent_payments
from app.schemas.dashboard import (
    DashboardAnalytics,
    DashboardDailyMetric,
    DashboardPayment,
    DashboardStatusBreakdown,
    DashboardSummary,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

MONTH_NAMES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Resumo da operação",
    description="Retorna os principais indicadores e as cobranças mais recentes.",
)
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


@router.get(
    "/analytics",
    response_model=DashboardAnalytics,
    summary="Análise por mês e por dia",
    description=(
        "Organiza as cobranças do período escolhido por situação e por dia. "
        "Use year e month para trocar o período."
    ),
)
async def dashboard_analytics(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    session: AsyncSession = Depends(get_db_session),
) -> DashboardAnalytics:
    current_month = datetime.now(UTC)
    selected_year = year or current_month.year
    selected_month = month or current_month.month
    start = datetime(selected_year, selected_month, 1, tzinfo=UTC)
    next_month = (
        datetime(selected_year + 1, 1, 1, tzinfo=UTC)
        if selected_month == 12
        else datetime(selected_year, selected_month + 1, 1, tzinfo=UTC)
    )

    result = await session.execute(
        select(Payment)
        .where(Payment.created_at >= start, Payment.created_at < next_month)
        .order_by(Payment.created_at.asc())
    )
    payments = result.scalars().all()

    status_config: list[tuple[str, str]] = [
        ("approved", "Aprovadas"),
        ("pending", "Pendentes"),
        ("not_approved", "Não aprovadas"),
    ]
    breakdown = {
        key: {"count": 0, "amount": Decimal("0.00")} for key, _ in status_config
    }
    daily = {
        start.date() + timedelta(days=offset): {
            "total": 0,
            "approved": 0,
            "pending": 0,
            "not_approved": 0,
        }
        for offset in range((next_month - start).days)
    }

    for payment in payments:
        status_key = (
            "approved"
            if payment.status == PaymentStatus.APPROVED.value
            else "pending"
            if payment.status == PaymentStatus.PENDING.value
            else "not_approved"
        )
        amount = payment.amount or Decimal("0.00")
        breakdown[status_key]["count"] += 1
        breakdown[status_key]["amount"] += amount
        created_at = payment.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=UTC)
        payment_day = created_at.astimezone(UTC).date()
        if payment_day in daily:
            daily[payment_day]["total"] += 1
            daily[payment_day][status_key] += 1

    total_transactions = len(payments)
    approved_transactions = breakdown["approved"]["count"]
    pending_transactions = breakdown["pending"]["count"]
    not_approved_transactions = breakdown["not_approved"]["count"]
    gross_amount = sum((payment.amount for payment in payments), Decimal("0.00"))
    approved_amount = breakdown["approved"]["amount"]
    approval_rate = (
        (Decimal(approved_transactions) / Decimal(total_transactions) * Decimal(100))
        if total_transactions
        else Decimal("0.00")
    ).quantize(Decimal("0.01"))
    month_label = f"{MONTH_NAMES[selected_month - 1].capitalize()} de {selected_year}"

    return DashboardAnalytics(
        year=selected_year,
        month=selected_month,
        month_label=month_label,
        total_transactions=total_transactions,
        approved_transactions=approved_transactions,
        pending_transactions=pending_transactions,
        not_approved_transactions=not_approved_transactions,
        gross_amount=gross_amount,
        approved_amount=approved_amount,
        approval_rate=approval_rate,
        status_breakdown=[
            DashboardStatusBreakdown(
                status=key,
                label=label,
                count=breakdown[key]["count"],
                amount=breakdown[key]["amount"],
            )
            for key, label in status_config
        ],
        daily=[
            DashboardDailyMetric(
                date=day.isoformat(),
                label=f"{day.day:02d}",
                total=values["total"],
                approved=values["approved"],
                pending=values["pending"],
                not_approved=values["not_approved"],
            )
            for day, values in daily.items()
        ],
    )
