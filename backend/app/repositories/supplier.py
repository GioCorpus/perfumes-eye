from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Supplier


class SupplierRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, supplier_id: int) -> Optional[Supplier]:
        return self.db.get(Supplier, supplier_id)

    def get_by_slug(self, slug: str) -> Optional[Supplier]:
        stmt = select(Supplier).where(Supplier.slug == slug)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_name(self, name: str) -> Optional[Supplier]:
        stmt = select(Supplier).where(Supplier.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> tuple[list[Supplier], int]:
        stmt = select(Supplier)
        count_stmt = select(func.count(Supplier.id))

        if is_active is not None:
            stmt = stmt.where(Supplier.is_active == is_active)
            count_stmt = count_stmt.where(Supplier.is_active == is_active)

        if search:
            search_term = f"%{search.lower()}%"
            stmt = stmt.where(Supplier.name.ilike(search_term) | Supplier.slug.ilike(search_term))
            count_stmt = count_stmt.where(
                Supplier.name.ilike(search_term) | Supplier.slug.ilike(search_term)
            )

        total = self.db.execute(count_stmt).scalar() or 0
        stmt = stmt.order_by(Supplier.name)
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        items = self.db.execute(stmt).scalars().all()
        return items, total

    def create(self, supplier: Supplier) -> Supplier:
        self.db.add(supplier)
        self.db.flush()
        self.db.refresh(supplier)
        return supplier

    def update(self, supplier: Supplier, data: dict) -> Supplier:
        for key, value in data.items():
            if hasattr(supplier, key) and value is not None:
                setattr(supplier, key, value)
        self.db.flush()
        self.db.refresh(supplier)
        return supplier

    def delete(self, supplier_id: int) -> bool:
        supplier = self.get_by_id(supplier_id)
        if supplier:
            self.db.delete(supplier)
            self.db.flush()
            return True
        return False
