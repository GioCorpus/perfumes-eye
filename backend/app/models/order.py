from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.product import ProductVariant
    from app.models.shipment import OrderStatusHistory, Shipment
    from app.models.user import User


class OrderStatus(str, enum.Enum):  # noqa: UP042
    PENDING_PAYMENT = "pending_payment"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    FULFILLED = "fulfilled"


class PaymentStatus(str, enum.Enum):  # noqa: UP042
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentProvider(str, enum.Enum):  # noqa: UP042
    MERCADO_PAGO = "mercado_pago"
    CONEKTA = "conekta"
    SANDBOX = "sandbox"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    access_token: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    user: Mapped[User] = relationship("User", lazy="selectin")
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.id"), nullable=True, index=True)
    status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(OrderStatus), default=OrderStatus.PENDING_PAYMENT, nullable=False, index=True
    )
    customer_email: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_phone: Mapped[str] = mapped_column(String(30), nullable=True)
    customer_name: Mapped[str] = mapped_column(String(200), nullable=False)
    shipping_address_line1: Mapped[str] = mapped_column(String(200), nullable=False)
    shipping_address_line2: Mapped[str] = mapped_column(String(200), nullable=True)
    shipping_city: Mapped[str] = mapped_column(String(100), nullable=False)
    shipping_state: Mapped[str] = mapped_column(String(100), nullable=False)
    shipping_postal_code: Mapped[str] = mapped_column(String(10), nullable=False)
    shipping_country: Mapped[str] = mapped_column(String(2), default="MX", nullable=False)
    shipping_method: Mapped[str] = mapped_column(String(50), nullable=True)
    shipping_carrier: Mapped[str] = mapped_column(String(50), nullable=True)
    shipping_cost_mxn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    shipping_lead_time_days: Mapped[int] = mapped_column(Integer, nullable=True)
    subtotal_mxn: Mapped[int] = mapped_column(Integer, nullable=False)
    shipping_mxn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tax_mxn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    discount_mxn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_mxn: Mapped[int] = mapped_column(Integer, nullable=False)
    payment_id: Mapped[int] = mapped_column(ForeignKey("payments.id"), nullable=True, unique=True)
    payment: Mapped[Payment] = relationship(
        "Payment",
        lazy="selectin",
        foreign_keys=[payment_id],
        remote_side="Payment.id",
        uselist=False,
        post_update=True,
    )
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    customer_notes: Mapped[str] = mapped_column(Text, nullable=True)
    needs_review: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)
    confirmed_at: Mapped[str] = mapped_column(String(30), nullable=True)
    cancelled_at: Mapped[str] = mapped_column(String(30), nullable=True)
    items: Mapped[list[OrderItem]] = relationship(
        "OrderItem",
        back_populates="order",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="OrderItem.created_at",
    )
    shipments: Mapped[list[Shipment]] = relationship(
        "Shipment",
        back_populates="order",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="Shipment.created_at.desc()",
    )
    status_history: Mapped[list[OrderStatusHistory]] = relationship(
        "OrderStatusHistory",
        back_populates="order",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="OrderStatusHistory.created_at.desc()",
    )
    __table_args__ = (
        Index("ix_orders_user_status", "user_id", "status"),
        Index("ix_orders_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Order(id={self.id}, order_number='{self.order_number}', status={self.status}, total_mxn={self.total_mxn})>"


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True
    )
    order: Mapped[Order] = relationship("Order", back_populates="items", lazy="selectin")
    variant_id: Mapped[int] = mapped_column(
        ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant: Mapped[ProductVariant] = relationship("ProductVariant", lazy="selectin")
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_price_mxn: Mapped[int] = mapped_column(Integer, nullable=False)
    line_total_mxn: Mapped[int] = mapped_column(Integer, nullable=False)
    inventory_source: Mapped[str] = mapped_column(String(20), nullable=False)
    lead_time_days: Mapped[int] = mapped_column(Integer, nullable=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=True, index=True)
    unit_cost_mxn: Mapped[int] = mapped_column(Integer, nullable=True)
    batch_code: Mapped[str] = mapped_column(String(100), nullable=True, index=True)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)
    __table_args__ = (
        UniqueConstraint("order_id", "variant_id", name="uq_order_variant"),
        Index("ix_order_items_order_variant", "order_id", "variant_id"),
    )

    def __repr__(self) -> str:
        return f"<OrderItem(id={self.id}, order_id={self.order_id}, variant_id={self.variant_id}, qty={self.quantity})>"


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    order: Mapped[Order] = relationship(
        "Order",
        lazy="selectin",
        foreign_keys=[order_id],
        remote_side="Order.id",
        uselist=False,
    )
    provider: Mapped[PaymentProvider] = mapped_column(
        SQLEnum(PaymentProvider), nullable=False, index=True
    )
    external_payment_id: Mapped[str] = mapped_column(String(100), nullable=True, index=True)
    external_checkout_url: Mapped[str] = mapped_column(String(500), nullable=True)
    external_checkout_expires_at: Mapped[str] = mapped_column(String(30), nullable=True)
    amount_mxn: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False, index=True
    )
    last_webhook_event_id: Mapped[str] = mapped_column(String(100), nullable=True)
    last_webhook_at: Mapped[str] = mapped_column(String(30), nullable=True)
    payment_method: Mapped[str] = mapped_column(String(50), nullable=True)
    failure_reason: Mapped[str] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)
    confirmed_at: Mapped[str] = mapped_column(String(30), nullable=True)

    def __repr__(self) -> str:
        return f"<Payment(id={self.id}, order_id={self.order_id}, provider={self.provider}, status={self.status}, amount_mxn={self.amount_mxn})>"


class PaymentWebhookEvent(Base):
    __tablename__ = "payment_webhook_events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    provider: Mapped[PaymentProvider] = mapped_column(
        SQLEnum(PaymentProvider), nullable=False, index=True
    )
    external_event_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    processed: Mapped[bool] = mapped_column(default=False, nullable=False)
    processed_at: Mapped[str] = mapped_column(String(30), nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    payment_id: Mapped[int] = mapped_column(ForeignKey("payments.id"), nullable=True, index=True)
    received_at: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    __table_args__ = (
        UniqueConstraint("provider", "external_event_id", name="uq_webhook_provider_event"),
        Index("ix_webhook_provider_received", "provider", "received_at"),
    )

    def __repr__(self) -> str:
        return f"<PaymentWebhookEvent(id={self.id}, provider={self.provider}, event={self.event_type}, processed={self.processed})>"
