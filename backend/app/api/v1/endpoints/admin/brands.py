from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.schemas import BrandCreate, BrandList, BrandRead, BrandUpdate
from app.services import AdminCatalogService

router = APIRouter(prefix="/brands", tags=["Admin - Brands"])


def get_admin_service(db: Session = Depends(get_db)) -> AdminCatalogService:
    return AdminCatalogService(db)


@router.post("", response_model=BrandRead, status_code=status.HTTP_201_CREATED)
def create_brand(
    brand_data: BrandCreate,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Create a new brand (admin/staff only)."""
    try:
        return service.create_brand(brand_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=BrandList)
def list_brands(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """List all brands with pagination and filters (admin/staff only)."""
    return service.list_brands(page, page_size, is_active, search)


@router.get("/{brand_id}", response_model=BrandRead)
def get_brand(
    brand_id: int,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Get brand by ID (admin/staff only)."""
    brand = service.get_brand(brand_id)
    if not brand:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand


@router.patch("/{brand_id}", response_model=BrandRead)
def update_brand(
    brand_id: int,
    brand_data: BrandUpdate,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Update a brand (admin/staff only)."""
    try:
        brand = service.update_brand(brand_id, brand_data)
        if not brand:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
        return brand
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{brand_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_brand(
    brand_id: int,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Delete a brand (admin only)."""
    if not service.delete_brand(brand_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
