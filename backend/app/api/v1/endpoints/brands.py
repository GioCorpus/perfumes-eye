from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import BrandList, BrandRead
from app.services import CatalogService

router = APIRouter(prefix="/brands", tags=["Brands"])


def get_catalog_service(db: Session = Depends(get_db)) -> CatalogService:
    return CatalogService(db)


@router.get("", response_model=BrandList)
def list_brands(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    origin_type: Optional[str] = Query(None, description="ARABIAN or DESIGNER"),
    is_active: Optional[bool] = Query(None),
    service: CatalogService = Depends(get_catalog_service),
):
    return service.list_brands(page, page_size, origin_type, is_active)


@router.get("/{slug}", response_model=BrandRead)
def get_brand(
    slug: str,
    service: CatalogService = Depends(get_catalog_service),
):
    brand = service.get_brand(slug)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
    return brand
