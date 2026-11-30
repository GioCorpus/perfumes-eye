from typing import Optional

from sqlalchemy.orm import Session

from app.repositories import SupplierRepository
from app.schemas import SupplierCreate, SupplierList, SupplierRead, SupplierUpdate


class SupplierService:
    def __init__(self, db: Session):
        self.db = db
        self.suppliers = SupplierRepository(db)

    def get_supplier(self, supplier_id: int) -> Optional[SupplierRead]:
        supplier = self.suppliers.get_by_id(supplier_id)
        if supplier:
            return SupplierRead.model_validate(supplier)
        return None

    def get_supplier_by_slug(self, slug: str) -> Optional[SupplierRead]:
        supplier = self.suppliers.get_by_slug(slug)
        if supplier:
            return SupplierRead.model_validate(supplier)
        return None

    def list_suppliers(
        self,
        page: int = 1,
        page_size: int = 20,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> SupplierList:
        items, total = self.suppliers.get_all(page, page_size, is_active, search)
        return SupplierList(
            items=[SupplierRead.model_validate(s) for s in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )

    def create_supplier(self, supplier_data: SupplierCreate) -> SupplierRead:
        # Check for duplicate slug
        existing = self.suppliers.get_by_slug(supplier_data.slug)
        if existing:
            raise ValueError(f"Supplier with slug '{supplier_data.slug}' already exists")

        # Check for duplicate name
        existing = self.suppliers.get_by_name(supplier_data.name)
        if existing:
            raise ValueError(f"Supplier with name '{supplier_data.name}' already exists")

        from datetime import datetime

        from app.models import Supplier

        now = datetime.utcnow().isoformat() + "Z"
        supplier = Supplier(
            **supplier_data.model_dump(),
            created_at=now,
            updated_at=now,
        )
        created = self.suppliers.create(supplier)
        self.db.commit()
        return SupplierRead.model_validate(created)

    def update_supplier(
        self, supplier_id: int, supplier_data: SupplierUpdate
    ) -> Optional[SupplierRead]:
        supplier = self.suppliers.get_by_id(supplier_id)
        if not supplier:
            return None

        # Check for duplicate slug if updating
        if supplier_data.slug and supplier_data.slug != supplier.slug:
            existing = self.suppliers.get_by_slug(supplier_data.slug)
            if existing:
                raise ValueError(f"Supplier with slug '{supplier_data.slug}' already exists")

        # Check for duplicate name if updating
        if supplier_data.name and supplier_data.name != supplier.name:
            existing = self.suppliers.get_by_name(supplier_data.name)
            if existing:
                raise ValueError(f"Supplier with name '{supplier_data.name}' already exists")

        from datetime import datetime

        update_data = supplier_data.model_dump(exclude_none=True)
        update_data["updated_at"] = datetime.utcnow().isoformat() + "Z"
        updated = self.suppliers.update(supplier, update_data)
        self.db.commit()
        return SupplierRead.model_validate(updated)

    def delete_supplier(self, supplier_id: int) -> bool:
        supplier = self.suppliers.get_by_id(supplier_id)
        if not supplier:
            return False
        result = self.suppliers.delete(supplier_id)
        self.db.commit()
        return result
