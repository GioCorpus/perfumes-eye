from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models import InventoryMovement, InventoryMovementType, ProductVariant
from app.repositories import InventoryMovementRepository, ProductRepository
from app.schemas import (
    InventoryMovementCreate,
    InventoryMovementFilterParams,
    InventoryMovementList,
    InventoryMovementRead,
)


class InventoryMovementService:
    def __init__(self, db: Session):
        self.db = db
        self.movements = InventoryMovementRepository(db)
        self.products = ProductRepository(db)

    def _update_variant_stock(self, variant_id: int, quantity_delta: int) -> ProductVariant:
        """Update variant stock_on_hand atomically."""
        variant = self.db.get(ProductVariant, variant_id)
        if not variant:
            raise ValueError(f"Variant {variant_id} not found")

        new_stock = variant.stock_on_hand + quantity_delta
        if new_stock < 0:
            raise ValueError(
                f"Insufficient stock. Current: {variant.stock_on_hand}, requested change: {quantity_delta}"
            )

        variant.stock_on_hand = new_stock
        variant.updated_at = datetime.utcnow().isoformat() + "Z"
        self.db.flush()
        return variant

    def create_movement(
        self,
        movement_data: InventoryMovementCreate,
        actor_user_id: int,
    ) -> InventoryMovementRead:
        """Create an inventory movement and update variant stock atomically."""
        # Get variant for stock tracking
        variant = self.db.get(ProductVariant, movement_data.variant_id)
        if not variant:
            raise ValueError(f"Variant {movement_data.variant_id} not found")

        stock_before = variant.stock_on_hand

        # Update variant stock
        updated_variant = self._update_variant_stock(
            movement_data.variant_id, movement_data.quantity_delta
        )
        stock_after = updated_variant.stock_on_hand

        # Create movement record

        movement = InventoryMovement(
            variant_id=movement_data.variant_id,
            movement_type=InventoryMovementType(movement_data.movement_type),
            quantity_delta=movement_data.quantity_delta,
            stock_before=stock_before,
            stock_after=stock_after,
            unit_cost_mxn=movement_data.unit_cost_mxn,
            batch_code=movement_data.batch_code,
            supplier_id=movement_data.supplier_id,
            actor_user_id=actor_user_id,
            reference_number=movement_data.reference_number,
            notes=movement_data.notes,
            is_reconciled=False,
            created_at=datetime.utcnow().isoformat() + "Z",
        )

        created = self.movements.create(movement)
        self.db.commit()

        # Refresh with relationships
        result = self.movements.get_by_id(created.id)
        return InventoryMovementRead.model_validate(result)

    def get_movement(self, movement_id: int) -> Optional[InventoryMovementRead]:
        movement = self.movements.get_by_id(movement_id)
        if movement:
            return InventoryMovementRead.model_validate(movement)
        return None

    def list_movements(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: Optional[InventoryMovementFilterParams] = None,
    ) -> InventoryMovementList:
        filter_dict = filters.model_dump(exclude_none=True) if filters else {}
        items, total = self.movements.get_all(page, page_size, **filter_dict)
        return InventoryMovementList(
            items=[InventoryMovementRead.model_validate(m) for m in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )
