from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.product import Product


class Brand(Base):
    __tablename__ = "brands"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    origin_type: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True
    )  # ARABIAN, DESIGNER
    logo_url: Mapped[str] = mapped_column(String(500), nullable=True)
    website_url: Mapped[str] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)  # ISO datetime
    updated_at: Mapped[str] = mapped_column(String(30), nullable=False)  # ISO datetime

    # Relationships
    products: Mapped[list[Product]] = relationship(
        "Product", back_populates="brand", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Brand(id={self.id}, name='{self.name}', origin_type='{self.origin_type}')>"
