from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class DashboardPayment(BaseModel):
    id: UUID
    order_id: UUID
    amount: Decimal = Field(..., max_digits=12, decimal_places=2)
    method: str
    status: str


class DashboardSummary(BaseModel):
    total_transactions: int
    approved_transactions: int
    pending_transactions: int
    approved_amount: Decimal = Field(..., max_digits=12, decimal_places=2)
    approval_rate: Decimal = Field(..., max_digits=5, decimal_places=2)
    recent_payments: list[DashboardPayment]


class DashboardStatusBreakdown(BaseModel):
    status: str
    label: str
    count: int
    amount: Decimal = Field(..., max_digits=12, decimal_places=2)


class DashboardDailyMetric(BaseModel):
    date: str
    label: str
    total: int
    approved: int
    pending: int
    not_approved: int


class DashboardAnalytics(BaseModel):
    year: int
    month: int
    month_label: str
    total_transactions: int
    approved_transactions: int
    pending_transactions: int
    not_approved_transactions: int
    gross_amount: Decimal = Field(..., max_digits=12, decimal_places=2)
    approved_amount: Decimal = Field(..., max_digits=12, decimal_places=2)
    approval_rate: Decimal = Field(..., max_digits=5, decimal_places=2)
    status_breakdown: list[DashboardStatusBreakdown]
    daily: list[DashboardDailyMetric]
