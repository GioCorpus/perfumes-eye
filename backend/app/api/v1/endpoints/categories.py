from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import CategoryList, CategoryRead, CategoryTree
from app.services import CatalogService

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_catalog_service(db: Session = Depends(get_db)) -> CatalogService:
    return CatalogService(db)


@router.get("", response_model=CategoryList)
def list_categories(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    parent_id: Optional[int] = Query(None),
    gender: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    service: CatalogService = Depends(get_catalog_service),
):
    return service.list_categories(page, page_size, parent_id, gender, is_active)


@router.get("/tree", response_model=list[CategoryTree])
def get_category_tree(
    parent_id: Optional[int] = Query(None),
    service: CatalogService = Depends(get_catalog_service),
):
    return service.get_category_tree(parent_id)


@router.get("/{slug}", response_model=CategoryRead)
def get_category(
    slug: str,
    service: CatalogService = Depends(get_catalog_service),
):
    category = service.get_category(slug)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category
