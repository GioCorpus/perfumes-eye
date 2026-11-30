from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.schemas import SupplierCreate, SupplierList, SupplierRead, SupplierUpdate
from app.services import SupplierService

router = APIRouter(prefix="/suppliers", tags=["Admin - Suppliers"])


def get_supplier_service(db: Session = Depends(get_db)) -> SupplierService:
    return SupplierService(db)


@router.post("", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
def create_supplier(
    supplier_data: SupplierCreate,
    service: SupplierService = Depends(get_supplier_service),
    current_user=Depends(require_admin_or_staff),
):
    """Create a new supplier (admin/staff only)."""
    try:
        return service.create_supplier(supplier_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=SupplierList)
def list_suppliers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    service: SupplierService = Depends(get_supplier_service),
    current_user=Depends(require_admin_or_staff),
):
    """List all suppliers with pagination and filters (admin/staff only)."""
    return service.list_suppliers(page, page_size, is_active, search)


@router.get("/{supplier_id}", response_model=SupplierRead)
def get_supplier(
    supplier_id: int,
    service: SupplierService = Depends(get_supplier_service),
    current_user=Depends(require_admin_or_staff),
):
    """Get supplier by ID (admin/staff only)."""
    supplier = service.get_supplier(supplier_id)
    if not supplier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return supplier


@router.patch("/{supplier_id}", response_model=SupplierRead)
def update_supplier(
    supplier_id: int,
    supplier_data: SupplierUpdate,
    service: SupplierService = Depends(get_supplier_service),
    current_user=Depends(require_admin_or_staff),
):
    """Update a supplier (admin/staff only)."""
    try:
        supplier = service.update_supplier(supplier_id, supplier_data)
        if not supplier:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
        return supplier
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier(
    supplier_id: int,
    service: SupplierService = Depends(get_supplier_service),
    current_user=Depends(require_admin_or_staff),
):
    """Delete a supplier (admin only)."""
    if not service.delete_supplier(supplier_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
