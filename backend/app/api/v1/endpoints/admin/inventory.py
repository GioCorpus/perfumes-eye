
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.models import User
from app.schemas import (
    InventoryMovementCreate,
    InventoryMovementFilterParams,
    InventoryMovementList,
    InventoryMovementRead,
)
from app.services import InventoryMovementService

router = APIRouter(prefix="/inventory", tags=["Admin - Inventory"])


def get_movement_service(db: Annotated[Session, Depends(get_db)]) -> InventoryMovementService:
    return InventoryMovementService(db)


@router.post(
    "/movements", response_model=InventoryMovementRead, status_code=status.HTTP_201_CREATED
)
def create_movement(
    movement_data: InventoryMovementCreate,
    service: Annotated[InventoryMovementService, Depends(get_movement_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> InventoryMovementRead:
    """Record a new inventory movement (admin/staff only)."""
    try:
        return service.create_movement(movement_data, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.get("/movements", response_model=InventoryMovementList)
def list_movements(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    variant_id: Annotated[int | None, Query()] = None,
    movement_type: Annotated[str | None, Query()] = None,
    supplier_id: Annotated[int | None, Query()] = None,
    actor_user_id: Annotated[int | None, Query()] = None,
    batch_code: Annotated[str | None, Query()] = None,
    date_from: Annotated[str | None, Query(description="ISO date string")] = None,
    date_to: Annotated[str | None, Query(description="ISO date string")] = None,
    service: Annotated[InventoryMovementService, Depends(get_movement_service)] = None,
    current_user: Annotated[User, Depends(require_admin_or_staff)] = None,
) -> InventoryMovementList:
    """List inventory movements with pagination and filters (admin/staff only)."""
    filters = InventoryMovementFilterParams(
        variant_id=variant_id,
        movement_type=movement_type,
        supplier_id=supplier_id,
        actor_user_id=actor_user_id,
        batch_code=batch_code,
        date_from=date_from,
        date_to=date_to,
    )
    return service.list_movements(page, page_size, filters)


@router.get("/movements/{movement_id}", response_model=InventoryMovementRead)
def get_movement(
    movement_id: int,
    service: Annotated[InventoryMovementService, Depends(get_movement_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> InventoryMovementRead:
    """Get inventory movement by ID (admin/staff only)."""
    movement = service.get_movement(movement_id)
    if not movement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movement not found")
    return movement


@router.get("/summary")
def get_inventory_summary(
    variant_id: Annotated[int | None, Query()] = None,
    inventory_source: Annotated[str | None, Query()] = None,
    service: Annotated[InventoryMovementService, Depends(get_movement_service)] = None,
    current_user: Annotated[User, Depends(require_admin_or_staff)] = None,
) -> dict:
    """Get inventory summary by variant (admin/staff only)."""
    from sqlalchemy import select

    from app.models import Inventory, InventorySource, ProductVariant

    stmt = (
        select(
            ProductVariant.id.label("variant_id"),
            ProductVariant.sku,
            ProductVariant.name.label("variant_name"),
            ProductVariant.inventory_source,
            ProductVariant.stock_on_hand,
            ProductVariant.unit_cost_mxn,
            ProductVariant.batch_code,
            Inventory.available_quantity,
            Inventory.reorder_point,
            Inventory.is_tracked,
        )
        .join(Inventory, Inventory.variant_id == ProductVariant.id, isouter=True)
        .where(ProductVariant.is_active)
    )

    if variant_id is not None:
        stmt = stmt.where(ProductVariant.id == variant_id)

    if inventory_source is not None:
        stmt = stmt.where(ProductVariant.inventory_source == InventorySource(inventory_source))

    results = service.db.execute(stmt).all()

    items = []
    for row in results:
        items.append(
            {
                "variant_id": row.variant_id,
                "sku": row.sku,
                "variant_name": row.variant_name,
                "inventory_source": row.inventory_source,
                "stock_on_hand": row.stock_on_hand,
                "available_quantity": row.available_quantity or 0,
                "unit_cost_mxn": row.unit_cost_mxn,
                "batch_code": row.batch_code,
                "reorder_point": row.reorder_point or 0,
                "is_tracked": row.is_tracked,
            }
        )

    return {
        "items": items,
        "total": len(items),
    }
