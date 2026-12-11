from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Order,
    Payment,
    PaymentStatus,
)

if TYPE_CHECKING:
    pass


class AdminDashboardRepository:
    def __init__(self, db: Session):
        self.db = db

    def _now_iso(self) -> str:
        return datetime.now(UTC).isoformat().replace("+00:00", "Z")

    def get_revenue_metrics(self) -> tuple[Decimal, int, Decimal]:
        stmt = (
            select(func.sum(Order.total_mxn))
            .join(Payment)
            .where(Payment.status == PaymentStatus.SUCCEEDED)
        )
        total_revenue = Decimal(str(self.db.execute(stmt).scalar() or 0))
        stmt = (
            select(func.count(Order.id))
            .join(Payment)
            .where(Payment.status == PaymentStatus.SUCCEEDED)
        )
        paid_order_count = self.db.execute(stmt).scalar() or 0
        avg_order_value = total_revenue / paid_order_count if paid_order_count > 0 else Decimal("0")
        return total_revenue, paid_order_count, avg_order_value
