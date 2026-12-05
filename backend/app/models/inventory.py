from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.product import ProductVariant


class Inventory(Base):
    __tablename__ = "inventories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    variant_id: Mapped[int] = mapped_column(
        ForeignKey("product_variants.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    variant: Mapped[ProductVariant] = relationship(
        "ProductVariant", back_populates="inventory", lazy="selectin"
    )

    # Stock tracking
    stock_on_hand: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reserved_quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    available_quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Low stock alert threshold
    low_stock_threshold: Mapped[int] = mapped_column(Integer, default=10, nullable=False)

    # Reorder / supplier info
    reorder_point: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    reorder_quantity: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    supplier_sku: Mapped[str] = mapped_column(String(100), nullable=True)
    supplier_lead_time_days: Mapped[int] = mapped_column(Integer, nullable=True)

    # Location / warehouse
    warehouse_location: Mapped[str] = mapped_column(String(100), nullable=True)

    # Status
    is_tracked: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    allow_backorder: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)
    last_counted_at: Mapped[str] = mapped_column(String(30), nullable=True)

    __table_args__ = (
        Index("ix_inventory_available", "available_quantity"),
        Index("ix_inventory_reorder", "reorder_point", "stock_on_hand"),
    )

    def __repr__(self) -> str:
        return f"<Inventory(id={self.id}, variant_id={self.variant_id}, available={self.available_quantity})>"
