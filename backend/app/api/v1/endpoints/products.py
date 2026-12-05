
from typing import Annotated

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


def get_catalog_service(db: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(db)


@router.get("", response_model=ProductList)
def list_products(
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
    q: Annotated[str | None, Query(description="Search query")] = None,
    origin_type: Annotated[str | None, Query(description="ARABIAN or DESIGNER")] = None,
    brand: Annotated[str | None, Query(description="Brand slug")] = None,
    category: Annotated[str | None, Query(description="Category slug")] = None,
    gender: Annotated[str | None, Query(description="MEN, WOMEN, UNISEX")] = None,
    olfactory_family: Annotated[str | None, Query(description="Olfactory family")] = None,
    inventory_source: Annotated[
        str | None, Query(description="OWN_STOCK, SUPPLIER_STOCK, MADE_TO_ORDER")
    ] = None,
    min_price: Annotated[int | None, Query(description="Min price in MXN cents")] = None,
    max_price: Annotated[int | None, Query(description="Max price in MXN cents")] = None,
    is_featured: Annotated[bool | None, Query(description="Featured products only")] = None,
    is_new_arrival: Annotated[bool | None, Query(description="New arrivals only")] = None,
    sort: Annotated[
        str, Query(description="Sort: featured, price_asc, price_desc, newest, name_asc, name_desc")
    ] = "featured",
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> ProductList:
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
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> list[ProductRead]:
    return service.get_featured(limit)


@router.get("/new-arrivals", response_model=list[ProductRead])
def get_new_arrivals(
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> list[ProductRead]:
    return service.get_new_arrivals(limit)


@router.get("/gender/{gender}", response_model=list[ProductRead])
def get_products_by_gender(
    gender: str,
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> list[ProductRead]:
    if gender.upper() not in ["MEN", "WOMEN", "UNISEX"]:
        raise HTTPException(status_code=400, detail="Invalid gender")
    return service.get_by_gender(gender.upper(), limit)


@router.get("/{slug}", response_model=ProductDetail)
def get_product(
    slug: str,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> ProductDetail:
    product = service.get_product(slug)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/{slug}/related", response_model=list[ProductRead])
def get_related_products(
    slug: str,
    limit: Annotated[int, Query(ge=1, le=10)] = 4,
    service: Annotated[CatalogService, Depends(get_catalog_service)] = None,
) -> list[ProductRead]:
    product = service.get_product(slug)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return service.get_related(product.id, limit)
