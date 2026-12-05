
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import BrandList, BrandRead
from app.services import CatalogService

router = APIRouter(prefix="/brands", tags=["Brands"])


def get_catalog_service(db: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(db)


@router.get("", response_model=BrandList)
def list_brands(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    origin_type: Annotated[str | None, Query(description="ARABIAN or DESIGNER")] = None,
    is_active: Annotated[bool | None, Query()] = None,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> BrandList:
    return service.list_brands(page, page_size, origin_type, is_active)


@router.get("/{slug}", response_model=BrandRead)
def get_brand(
    slug: str,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> BrandRead:
    brand = service.get_brand(slug)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
    return brand
