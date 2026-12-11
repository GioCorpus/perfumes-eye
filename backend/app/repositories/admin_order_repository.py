from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    Brand,
    Order,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentStatus,
    Product,
    ProductVariant,
)
from app.models.shipment import OrderStatusHistory

if TYPE_CHECKING:
    pass


class AdminOrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def _now_iso(self) -> str:
        return datetime.now(UTC).isoformat().replace("+00:00", "Z")

    def list_orders(
        self,
        page: int = 1,
        page_size: int = 20,
        status: OrderStatus | None = None,
        payment_status: PaymentStatus | None = None,
        origin_type: str | None = None,
        q: str | None = None,
    ) -> tuple[list[Order], int]:
        stmt = (
            select(Order)
            .options(
                selectinload(Order.items)
                .selectinload(OrderItem.variant)
                .selectinload(ProductVariant.product)
                .selectinload(Product.brand),
                selectinload(Order.payment),
                selectinload(Order.shipments),
            )
            .order_by(desc(Order.created_at))
        )

        count_stmt = select(func.count(Order.id))

        if status:
            stmt = stmt.where(Order.status == status)
            count_stmt = count_stmt.where(Order.status == status)

        if payment_status:
            stmt = stmt.join(Payment).where(Payment.status == payment_status)
            count_stmt = count_stmt.join(Payment).where(Payment.status == payment_status)

        if origin_type:
            stmt = (
                stmt.join(Order.items)
                .join(ProductVariant.product)
                .join(Product.brand)
                .where(Brand.origin_type == origin_type)
            )
            count_stmt = (
                count_stmt.join(Order.items)
                .join(ProductVariant.product)
                .join(Product.brand)
                .where(Brand.origin_type == origin_type)
            )

        if q:
            search = f"%{q}%"
            stmt = stmt.where(
                (Order.order_number.ilike(search))
                | (Order.customer_name.ilike(search))
                | (Order.customer_phone.ilike(search))
            )
            count_stmt = count_stmt.where(
                (Order.order_number.ilike(search))
                | (Order.customer_name.ilike(search))
                | (Order.customer_phone.ilike(search))
            )

        total = self.db.execute(count_stmt).scalar() or 0
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        orders = self.db.execute(stmt).unique().scalars().all()
        return list(orders), total

    def get_order_by_id(self, order_id: int) -> Order | None:
        stmt = (
            select(Order)
            .where(Order.id == order_id)
            .options(
                selectinload(Order.items)
                .selectinload(OrderItem.variant)
                .selectinload(ProductVariant.product)
                .selectinload(Product.brand),
                selectinload(Order.payment),
                selectinload(Order.shipments),
                selectinload(Order.status_history).selectinload(OrderStatusHistory.actor),
            )
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()
