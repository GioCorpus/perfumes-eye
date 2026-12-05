from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.product import ProductVariant
    from app.models.supplier import Supplier
    from app.models.user import User


class InventoryMovementType(str, enum.Enum):  # noqa: UP042
    INBOUND = "inbound"  # Stock received from supplier/purchase
    OUTBOUND = "outbound"  # Stock shipped/sold
    ADJUSTMENT_INCREASE = "adjustment_increase"  # Positive adjustment (found stock)
    ADJUSTMENT_DECREASE = "adjustment_decrease"  # Negative adjustment (damage/loss/theft)
    SUPPLIER_STOCK_UPDATE = "supplier_stock_update"  # Supplier stock availability change
    RETURN = "return"  # Customer return
    TRANSFER_IN = "transfer_in"  # Transfer from another location
    TRANSFER_OUT = "transfer_out"  # Transfer to another location
    MADE_TO_ORDER_ALLOCATED = "made_to_order_allocated"  # MTO stock allocated
    MADE_TO_ORDER_RELEASED = "made_to_order_released"  # MTO stock released


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Variant reference
    variant_id: Mapped[int] = mapped_column(
        ForeignKey("product_variants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    variant: Mapped[ProductVariant] = relationship(
        "ProductVariant", back_populates="inventory_movements", lazy="selectin"
    )

    # Movement details
    movement_type: Mapped[InventoryMovementType] = mapped_column(
        SQLEnum(InventoryMovementType), nullable=False, index=True
    )
    quantity_delta: Mapped[int] = mapped_column(Integer, nullable=False)  # Positive or negative
    stock_before: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_after: Mapped[int] = mapped_column(Integer, nullable=False)

    # Cost & batch traceability
    unit_cost_mxn: Mapped[int] = mapped_column(Integer, nullable=True)  # Cost in MXN cents
    batch_code: Mapped[str] = mapped_column(String(100), nullable=True, index=True)

    # Supplier reference (for inbound/supplier stock updates)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=True, index=True)
    supplier: Mapped[Supplier] = relationship("Supplier", lazy="selectin")

    # Actor (user who made the movement)
    actor_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    actor: Mapped[User] = relationship("User", lazy="selectin")

    # Additional context
    reference_number: Mapped[str] = mapped_column(
        String(100), nullable=True
    )  # PO#, SO#, RMA#, etc.
    notes: Mapped[str] = mapped_column(Text, nullable=True)

    # Metadata
    is_reconciled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False, index=True)

    __table_args__ = (
        # Index for audit queries by variant + date
        Index("ix_inventory_movements_variant_created", "variant_id", "created_at"),
        # Index for supplier movements
        Index("ix_inventory_movements_supplier_created", "supplier_id", "created_at"),
        # Index for actor movements
        Index("ix_inventory_movements_actor_created", "actor_user_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<InventoryMovement(id={self.id}, variant_id={self.variant_id}, type={self.movement_type}, delta={self.quantity_delta})>"
