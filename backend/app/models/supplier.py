from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.product import ProductVariant


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(220), unique=True, nullable=False, index=True)
    contact_name: Mapped[str] = mapped_column(String(200), nullable=True)
    contact_email: Mapped[str] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str] = mapped_column(String(50), nullable=True)
    address: Mapped[str] = mapped_column(Text, nullable=True)
    tax_id: Mapped[str] = mapped_column(String(50), nullable=True)  # RFC for Mexico
    payment_terms: Mapped[str] = mapped_column(
        String(100), nullable=True
    )  # e.g., "NET30", "NET60", "PREPAID"
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_preferred: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    # Relationships
    variants: Mapped[list[ProductVariant]] = relationship(
        "ProductVariant", back_populates="supplier", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Supplier(id={self.id}, name='{self.name}', slug='{self.slug}')>"
