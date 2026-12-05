
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import CategoryList, CategoryRead, CategoryTree
from app.services import CatalogService

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_catalog_service(db: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(db)


@router.get("", response_model=CategoryList)
def list_categories(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    parent_id: Annotated[int | None, Query()] = None,
    gender: Annotated[str | None, Query()] = None,
    is_active: Annotated[bool | None, Query()] = None,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> CategoryList:
    return service.list_categories(page, page_size, parent_id, gender, is_active)


@router.get("/tree", response_model=list[CategoryTree])
def get_category_tree(
    parent_id: Annotated[int | None, Query()] = None,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> list[CategoryTree]:
    return service.get_category_tree(parent_id)


@router.get("/{slug}", response_model=CategoryRead)
def get_category(
    slug: str,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> CategoryRead:
    category = service.get_category(slug)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category
