from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Brand


class BrandRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, brand_id: int) -> Optional[Brand]:
        return self.db.get(Brand, brand_id)

    def get_by_slug(self, slug: str) -> Optional[Brand]:
        stmt = select(Brand).where(Brand.slug == slug)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_name(self, name: str) -> Optional[Brand]:
        stmt = select(Brand).where(Brand.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
        origin_type: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> tuple[list[Brand], int]:
        stmt = select(Brand)
        count_stmt = select(func.count(Brand.id))

        if origin_type:
            stmt = stmt.where(Brand.origin_type == origin_type)
            count_stmt = count_stmt.where(Brand.origin_type == origin_type)
        if is_active is not None:
            stmt = stmt.where(Brand.is_active == is_active)
            count_stmt = count_stmt.where(Brand.is_active == is_active)

        total = self.db.execute(count_stmt).scalar() or 0
        stmt = stmt.order_by(Brand.display_order if hasattr(Brand, "display_order") else Brand.name)
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        items = self.db.execute(stmt).scalars().all()
        return items, total

    def create(self, brand: Brand) -> Brand:
        self.db.add(brand)
        self.db.flush()
        self.db.refresh(brand)
        return brand

    def update(self, brand: Brand, data: dict) -> Brand:
        for key, value in data.items():
            if hasattr(brand, key) and value is not None:
                setattr(brand, key, value)
        self.db.flush()
        self.db.refresh(brand)
        return brand

    def delete(self, brand_id: int) -> bool:
        brand = self.get_by_id(brand_id)
        if brand:
            self.db.delete(brand)
            self.db.flush()
            return True
        return False
