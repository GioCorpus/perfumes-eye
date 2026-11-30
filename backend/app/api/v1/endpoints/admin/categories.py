from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.schemas import CategoryCreate, CategoryList, CategoryRead, CategoryUpdate
from app.services import AdminCatalogService

router = APIRouter(prefix="/categories", tags=["Admin - Categories"])


def get_admin_service(db: Session = Depends(get_db)) -> AdminCatalogService:
    return AdminCatalogService(db)


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    category_data: CategoryCreate,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Create a new category (admin/staff only)."""
    try:
        return service.create_category(category_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=CategoryList)
def list_categories(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    parent_id: Optional[int] = Query(None),
    gender: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """List all categories with pagination and filters (admin/staff only)."""
    return service.list_categories(page, page_size, parent_id, gender, is_active)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(
    category_id: int,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Get category by ID (admin/staff only)."""
    category = service.get_category(category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Update a category (admin/staff only)."""
    try:
        category = service.update_category(category_id, category_data)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        return category
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    service: AdminCatalogService = Depends(get_admin_service),
    current_user=Depends(require_admin_or_staff),
):
    """Delete a category (admin only)."""
    if not service.delete_category(category_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
