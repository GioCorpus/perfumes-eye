from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.product import ProductVariant
    from app.models.user import User


class CartStatus(str, enum.Enum):  # noqa: UP042
    ACTIVE = "active"
    CONVERTED = "converted"  # Converted to order
    ABANDONED = "abandoned"
    EXPIRED = "expired"


class Cart(Base):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_token: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    user: Mapped[User] = relationship("User", lazy="selectin")
    status: Mapped[CartStatus] = mapped_column(
        SQLEnum(CartStatus), default=CartStatus.ACTIVE, nullable=False, index=True
    )
    expires_at: Mapped[str] = mapped_column(String(30), nullable=False)  # ISO datetime
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    items: Mapped[list[CartItem]] = relationship(
        "CartItem",
        back_populates="cart",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="CartItem.created_at",
    )

    __table_args__ = (
        Index("ix_carts_user_status", "user_id", "status"),
        Index("ix_carts_expires", "expires_at"),
    )

    def __repr__(self) -> str:
        return f"<Cart(id={self.id}, session_token='{self.session_token[:12]}...', status={self.status})>"


class CartItem(Base):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cart_id: Mapped[int] = mapped_column(
        ForeignKey("carts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cart: Mapped[Cart] = relationship("Cart", back_populates="items", lazy="selectin")
    variant_id: Mapped[int] = mapped_column(
        ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant: Mapped[ProductVariant] = relationship("ProductVariant", lazy="selectin")
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_price_snapshot_mxn: Mapped[int] = mapped_column(
        Integer, nullable=False
    )  # Price in MXN cents at time of add
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    __table_args__ = (
        UniqueConstraint("cart_id", "variant_id", name="uq_cart_variant"),
        Index("ix_cart_items_cart_variant", "cart_id", "variant_id"),
    )

    def __repr__(self) -> str:
        return f"<CartItem(id={self.id}, cart_id={self.cart_id}, variant_id={self.variant_id}, qty={self.quantity})>"
