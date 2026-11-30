from datetime import datetime
from typing import Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.orm import Session, selectinload

from app.models import InventoryMovement, ProductVariant


class InventoryMovementRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, movement_id: int) -> Optional[InventoryMovement]:
        stmt = (
            select(InventoryMovement)
            .options(
                selectinload(InventoryMovement.variant).selectinload(ProductVariant.product),
                selectinload(InventoryMovement.supplier),
                selectinload(InventoryMovement.actor),
            )
            .where(InventoryMovement.id == movement_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
        variant_id: Optional[int] = None,
        movement_type: Optional[str] = None,
        supplier_id: Optional[int] = None,
        actor_user_id: Optional[int] = None,
        batch_code: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> tuple[list[InventoryMovement], int]:
        stmt = select(InventoryMovement).options(
            selectinload(InventoryMovement.variant).selectinload(ProductVariant.product),
            selectinload(InventoryMovement.supplier),
            selectinload(InventoryMovement.actor),
        )
        count_stmt = select(func.count(InventoryMovement.id))

        conditions = []

        if variant_id is not None:
            conditions.append(InventoryMovement.variant_id == variant_id)

        if movement_type is not None:
            conditions.append(InventoryMovement.movement_type == movement_type)

        if supplier_id is not None:
            conditions.append(InventoryMovement.supplier_id == supplier_id)

        if actor_user_id is not None:
            conditions.append(InventoryMovement.actor_user_id == actor_user_id)

        if batch_code is not None:
            conditions.append(InventoryMovement.batch_code.ilike(f"%{batch_code}%"))

        if date_from is not None:
            try:
                from_date = datetime.fromisoformat(date_from.replace("Z", "+00:00"))
                conditions.append(InventoryMovement.created_at >= from_date.isoformat())
            except ValueError:
                pass

        if date_to is not None:
            try:
                to_date = datetime.fromisoformat(date_to.replace("Z", "+00:00"))
                conditions.append(InventoryMovement.created_at <= to_date.isoformat())
            except ValueError:
                pass

        if conditions:
            stmt = stmt.where(and_(*conditions))
            count_stmt = count_stmt.where(and_(*conditions))

        total = self.db.execute(count_stmt).scalar() or 0
        stmt = stmt.order_by(desc(InventoryMovement.created_at))
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        items = self.db.execute(stmt).scalars().all()
        return items, total

    def create(self, movement: InventoryMovement) -> InventoryMovement:
        self.db.add(movement)
        self.db.flush()
        self.db.refresh(movement)
        return movement
