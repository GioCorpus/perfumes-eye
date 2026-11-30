from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Category


class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, category_id: int) -> Optional[Category]:
        return self.db.get(Category, category_id)

    def get_by_slug(self, slug: str) -> Optional[Category]:
        stmt = select(Category).where(Category.slug == slug)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
        parent_id: Optional[int] = None,
        include_children: bool = False,
        gender: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> tuple[list[Category], int]:
        stmt = select(Category)
        count_stmt = select(func.count(Category.id))

        if parent_id is not None:
            stmt = stmt.where(Category.parent_id == parent_id)
            count_stmt = count_stmt.where(Category.parent_id == parent_id)
        elif not include_children:
            # Only top-level categories by default
            stmt = stmt.where(Category.parent_id.is_(None))
            count_stmt = count_stmt.where(Category.parent_id.is_(None))
        # If include_children=True, no parent filter is applied (returns all)

        if gender:
            stmt = stmt.where(Category.gender == gender)
            count_stmt = count_stmt.where(Category.gender == gender)
        if is_active is not None:
            stmt = stmt.where(Category.is_active == is_active)
            count_stmt = count_stmt.where(Category.is_active == is_active)

        total = self.db.execute(count_stmt).scalar() or 0
        stmt = stmt.order_by(Category.display_order, Category.name)
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        items = self.db.execute(stmt).scalars().all()
        return items, total

    def get_tree(self, parent_id: Optional[int] = None) -> list[Category]:
        """Get full category tree starting from parent_id (or roots if None)."""
        if parent_id is None:
            stmt = select(Category).where(Category.parent_id.is_(None)).where(Category.is_active)
        else:
            stmt = select(Category).where(Category.parent_id == parent_id).where(Category.is_active)
        stmt = stmt.order_by(Category.display_order, Category.name)
        return self.db.execute(stmt).scalars().all()

    def get_children(self, parent_id: int) -> list[Category]:
        stmt = select(Category).where(Category.parent_id == parent_id).where(Category.is_active)
        stmt = stmt.order_by(Category.display_order, Category.name)
        return self.db.execute(stmt).scalars().all()

    def create(self, category: Category) -> Category:
        self.db.add(category)
        self.db.flush()
        self.db.refresh(category)
        return category

    def update(self, category: Category, data: dict) -> Category:
        for key, value in data.items():
            if hasattr(category, key) and value is not None:
                setattr(category, key, value)
        self.db.flush()
        self.db.refresh(category)
        return category

    def delete(self, category_id: int) -> bool:
        category = self.get_by_id(category_id)
        if category:
            self.db.delete(category)
            self.db.flush()
            return True
        return False
