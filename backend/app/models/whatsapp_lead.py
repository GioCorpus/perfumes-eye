from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, Index, Integer, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.cart import Cart
    from app.models.order import Order


class WhatsAppLeadStatus(str, enum.Enum):  # noqa: UP042
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    CONVERTED = "converted"
    CLOSED = "closed"


class WhatsAppLeadSource(str, enum.Enum):  # noqa: UP042
    PRODUCT_DETAIL = "product_detail"
    CART = "cart"
    CHECKOUT = "checkout"
    ORDER_CONFIRMATION = "order_confirmation"
    FLOATING_CONCIERGE = "floating_concierge"


class WhatsAppLead(Base):
    __tablename__ = "whatsapp_leads"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    lead_code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    source_context: Mapped[WhatsAppLeadSource] = mapped_column(
        SQLEnum(WhatsAppLeadSource), nullable=False, index=True
    )
    status: Mapped[WhatsAppLeadStatus] = mapped_column(
        SQLEnum(WhatsAppLeadStatus), default=WhatsAppLeadStatus.NEW, nullable=False, index=True
    )
    customer_name: Mapped[str] = mapped_column(String(200), nullable=True)
    customer_phone: Mapped[str] = mapped_column(String(30), nullable=True)
    postal_code: Mapped[str] = mapped_column(String(10), nullable=True)
    items_snapshot: Mapped[dict] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"), nullable=False, default=dict
    )
    subtotal_mxn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.id"), nullable=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=True, index=True)
    generated_message: Mapped[str] = mapped_column(Text, nullable=False)
    admin_notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    # Relationships
    cart: Mapped[Cart] = relationship("Cart", lazy="selectin", foreign_keys=[cart_id])
    order: Mapped[Order] = relationship("Order", lazy="selectin", foreign_keys=[order_id])

    __table_args__ = (
        Index("ix_whatsapp_leads_source_status", "source_context", "status"),
        Index("ix_whatsapp_leads_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<WhatsAppLead(id={self.id}, lead_code='{self.lead_code}', source={self.source_context}, status={self.status})>"
