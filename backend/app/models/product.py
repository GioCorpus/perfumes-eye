from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.brand import Brand
    from app.models.category import Category
    from app.models.inventory import Inventory
    from app.models.inventory_movement import InventoryMovement
    from app.models.supplier import Supplier


class InventorySource(str, enum.Enum):  # noqa: UP042
    OWN_STOCK = "OWN_STOCK"
    SUPPLIER_STOCK = "SUPPLIER_STOCK"
    MADE_TO_ORDER = "MADE_TO_ORDER"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(220), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    short_description: Mapped[str] = mapped_column(Text, nullable=True)

    # Brand relationship
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"), nullable=False, index=True)
    brand: Mapped[Brand] = relationship("Brand", back_populates="products", lazy="selectin")

    # Category relationship
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=True, index=True)
    category: Mapped[Category] = relationship(
        "Category", back_populates="products", lazy="selectin"
    )

    # Product attributes
    gender: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    olfactory_family: Mapped[str] = mapped_column(String(50), nullable=True, index=True)
    concentration: Mapped[str] = mapped_column(String(30), nullable=True)

    # Olfactory pyramid
    top_notes: Mapped[str] = mapped_column(Text, nullable=True)
    heart_notes: Mapped[str] = mapped_column(Text, nullable=True)
    base_notes: Mapped[str] = mapped_column(Text, nullable=True)

    # SEO
    meta_title: Mapped[str] = mapped_column(String(200), nullable=True)
    meta_description: Mapped[str] = mapped_column(String(300), nullable=True)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_new_arrival: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    # Timestamps
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    # Relationships
    variants: Mapped[list[ProductVariant]] = relationship(
        "ProductVariant", back_populates="product", lazy="selectin", cascade="all, delete-orphan"
    )
    images: Mapped[list[ProductImage]] = relationship(
        "ProductImage",
        back_populates="product",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="ProductImage.display_order",
    )

    __table_args__ = (
        Index("ix_products_brand_category", "brand_id", "category_id"),
        Index("ix_products_gender_family", "gender", "olfactory_family"),
        Index("ix_products_featured_new", "is_featured", "is_new_arrival"),
    )

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, name='{self.name}', slug='{self.slug}')>"


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product: Mapped[Product] = relationship("Product", back_populates="variants", lazy="selectin")

    sku: Mapped[str] = mapped_column(String(60), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    size_ml: Mapped[int] = mapped_column(Integer, nullable=True)
    is_tester: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    price_mxn: Mapped[int] = mapped_column(Integer, nullable=False)
    compare_at_price_mxn: Mapped[int] = mapped_column(Integer, nullable=True)

    inventory_source: Mapped[InventorySource] = mapped_column(
        SQLEnum(InventorySource), nullable=False, index=True
    )
    stock_on_hand: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    lead_time_days: Mapped[int] = mapped_column(Integer, nullable=True)

    # Supplier relationship (for SUPPLIER_STOCK variants)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=True, index=True)
    supplier: Mapped[Supplier] = relationship(
        "Supplier", back_populates="variants", lazy="selectin"
    )

    # Cost tracking for inventory valuation
    unit_cost_mxn: Mapped[int] = mapped_column(Integer, nullable=True)  # Cost in MXN cents
    batch_code: Mapped[str] = mapped_column(String(100), nullable=True, index=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)

    inventory: Mapped[Inventory] = relationship(
        "Inventory",
        back_populates="variant",
        lazy="selectin",
        uselist=False,
        cascade="all, delete-orphan",
    )

    inventory_movements: Mapped[list[InventoryMovement]] = relationship(
        "InventoryMovement",
        back_populates="variant",
        lazy="selectin",
        order_by="InventoryMovement.created_at.desc()",
    )

    __table_args__ = (
        Index("ix_variants_product_active", "product_id", "is_active"),
        Index("ix_variants_inventory_source", "inventory_source"),
        Index("ix_variants_supplier", "supplier_id"),
        UniqueConstraint("product_id", "name", name="uq_variant_product_name"),
    )

    def __repr__(self) -> str:
        return f"<ProductVariant(id={self.id}, sku='{self.sku}', price_mxn={self.price_mxn}, source={self.inventory_source})>"


class ProductImage(Base):
    __tablename__ = "product_images"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product: Mapped[Product] = relationship("Product", back_populates="images", lazy="selectin")

    url: Mapped[str] = mapped_column(String(500), nullable=False)
    alt_text: Mapped[str] = mapped_column(String(200), nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[str] = mapped_column(String(30), nullable=False)

    def __repr__(self) -> str:
        return (
            f"<ProductImage(id={self.id}, product_id={self.product_id}, url='{self.url[:50]}...')>"
        )
