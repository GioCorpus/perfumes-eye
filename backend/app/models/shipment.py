from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.order import Order
    from app.models.user import User


class ShipmentStatus(str, enum.Enum):  # noqa: UP042
    CREATED = "created"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    RETURNED = "returned"
    FAILED = "failed"


class Shipment(Base):
    __tablename__ = "shipments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True
    )
    order: Mapped[Order] = relationship("Order", back_populates="shipments", lazy="selectin")

    carrier_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tracking_number: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    tracking_url: Mapped[str] = mapped_column(String(500), nullable=True)
    service_type: Mapped[str] = mapped_column(String(50), nullable=True)
    status: Mapped[ShipmentStatus] = mapped_column(
        SQLEnum(ShipmentStatus), default=ShipmentStatus.CREATED, nullable=False, index=True
    )
    shipped_at: Mapped[str] = mapped_column(String(30), nullable=True)
    delivered_at: Mapped[str] = mapped_column(String(30), nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    __table_args__ = (
        Index("ix_shipments_order_status", "order_id", "status"),
        Index("ix_shipments_tracking", "tracking_number"),
    )

    def __repr__(self) -> str:
        return f"<Shipment(id={self.id}, order_id={self.order_id}, carrier={self.carrier_name}, tracking={self.tracking_number}, status={self.status})>"


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True
    )
    order: Mapped[Order] = relationship("Order", back_populates="status_history", lazy="selectin")

    from_status: Mapped[str] = mapped_column(String(30), nullable=True)
    to_status: Mapped[str] = mapped_column(String(30), nullable=False)
    actor_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    actor: Mapped[User] = relationship("User", lazy="selectin")
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False, index=True)

    __table_args__ = (
        Index("ix_order_status_history_order_created", "order_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<OrderStatusHistory(id={self.id}, order_id={self.order_id}, {self.from_status} -> {self.to_status})>"
