from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import (
    ProductDetail,
    ProductFilterParams,
    ProductList,
    ProductRead,
)
from app.services import CatalogService

router = APIRouter(prefix="/products", tags=["Products"])


def get_catalog_service(db: Session = Depends(get_db)) -> CatalogService:
    return CatalogService(db)


@router.get("", response_model=ProductList)
def list_products(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    origin_type: Optional[str] = Query(None, description="ARABIAN or DESIGNER"),
    brand: Optional[str] = Query(None, description="Brand slug"),
    category: Optional[str] = Query(None, description="Category slug"),
    gender: Optional[str] = Query(None, description="MEN, WOMEN, UNISEX"),
    olfactory_family: Optional[str] = Query(None, description="Olfactory family"),
    inventory_source: Optional[str] = Query(
        None, description="OWN_STOCK, SUPPLIER_STOCK, MADE_TO_ORDER"
    ),
    min_price: Optional[int] = Query(None, description="Min price in MXN cents"),
    max_price: Optional[int] = Query(None, description="Max price in MXN cents"),
    is_featured: Optional[bool] = Query(None, description="Featured products only"),
    is_new_arrival: Optional[bool] = Query(None, description="New arrivals only"),
    sort: str = Query(
        "featured", description="Sort: featured, price_asc, price_desc, newest, name_asc, name_desc"
    ),
    service: CatalogService = Depends(get_catalog_service),
):
    filters = ProductFilterParams(
        q=q,
        origin_type=origin_type,
        brand=brand,
        category=category,
        gender=gender,
        olfactory_family=olfactory_family,
        inventory_source=inventory_source,
        min_price=min_price,
        max_price=max_price,
        is_featured=is_featured,
        is_new_arrival=is_new_arrival,
    )
    return service.list_products(page, page_size, filters, sort)


@router.get("/featured", response_model=list[ProductRead])
def get_featured_products(
    limit: int = Query(8, ge=1, le=20),
    service: CatalogService = Depends(get_catalog_service),
):
    return service.get_featured(limit)


@router.get("/new-arrivals", response_model=list[ProductRead])
def get_new_arrivals(
    limit: int = Query(8, ge=1, le=20),
    service: CatalogService = Depends(get_catalog_service),
):
    return service.get_new_arrivals(limit)


@router.get("/gender/{gender}", response_model=list[ProductRead])
def get_products_by_gender(
    gender: str,
    limit: int = Query(8, ge=1, le=20),
    service: CatalogService = Depends(get_catalog_service),
):
    if gender.upper() not in ["MEN", "WOMEN", "UNISEX"]:
        raise HTTPException(status_code=400, detail="Invalid gender")
    return service.get_by_gender(gender.upper(), limit)


@router.get("/{slug}", response_model=ProductDetail)
def get_product(
    slug: str,
    service: CatalogService = Depends(get_catalog_service),
):
    product = service.get_product(slug)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/{slug}/related", response_model=list[ProductRead])
def get_related_products(
    slug: str,
    limit: int = Query(4, ge=1, le=10),
    service: CatalogService = Depends(get_catalog_service),
):
    product = service.get_product(slug)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return service.get_related(product.id, limit)
