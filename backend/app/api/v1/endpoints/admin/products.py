
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.models import User
from app.schemas import (
    ProductCreate,
    ProductDetail,
    ProductList,
    ProductRead,
    ProductUpdate,
    ProductVariantCreate,
    ProductVariantRead,
    ProductVariantUpdate,
)
from app.services import AdminCatalogService

router = APIRouter(prefix="/products", tags=["Admin - Products"])


def get_admin_service(db: Annotated[Session, Depends(get_db)]) -> AdminCatalogService:
    return AdminCatalogService(db)


@router.post("", response_model=ProductDetail, status_code=status.HTTP_201_CREATED)
def create_product(
    product_data: ProductCreate,
    variants: Annotated[list[ProductVariantCreate] | None, Body()] = None,
    images: Annotated[list[dict] | None, Body()] = None,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)] = None,
    current_user: Annotated[User, Depends(require_admin_or_staff)] = None,
) -> ProductDetail:
    """Create a new product with optional variants and images (admin/staff only)."""
    try:
        return service.create_product(product_data, variants, images)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.get("", response_model=ProductList)
def list_products(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str | None, Query()] = None,
    origin_type: Annotated[str | None, Query()] = None,
    brand: Annotated[str | None, Query()] = None,
    category: Annotated[str | None, Query()] = None,
    gender: Annotated[str | None, Query()] = None,
    olfactory_family: Annotated[str | None, Query()] = None,
    inventory_source: Annotated[str | None, Query()] = None,
    min_price: Annotated[int | None, Query()] = None,
    max_price: Annotated[int | None, Query()] = None,
    is_featured: Annotated[bool | None, Query()] = None,
    is_new_arrival: Annotated[bool | None, Query()] = None,
    sort: Annotated[str, Query()] = "featured",
    service: Annotated[AdminCatalogService, Depends(get_admin_service)] = None,
    current_user: Annotated[User, Depends(require_admin_or_staff)] = None,
) -> ProductList:
    """List all products with pagination, filters, and sorting (admin/staff only)."""
    from app.repositories import ProductRepository
    from app.schemas import ProductFilterParams

    repo = ProductRepository(service.db)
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
    filter_dict = filters.model_dump(exclude_none=True)
    items, total = repo.get_all(page, page_size, filter_dict, sort)

    # Convert to ProductRead
    result_items = []
    for p in items:
        default_variant = next(
            (v for v in p.variants if v.is_default),
            p.variants[0] if p.variants else None,
        )
        primary_image = next(
            (img for img in p.images if img.is_primary),
            p.images[0] if p.images else None,
        )
        prices = [v.price_mxn for v in p.variants if v.is_active]
        min_p = min(prices) if prices else 0
        max_p = max(prices) if prices else 0
        has_discount = any(
            v.compare_at_price_mxn and v.compare_at_price_mxn > v.price_mxn for v in p.variants
        )

        from app.schemas import ProductVariantRead

        result_items.append(
            ProductRead(
                id=p.id,
                name=p.name,
                slug=p.slug,
                short_description=p.short_description,
                brand_id=p.brand_id,
                brand_name=p.brand.name,
                brand_slug=p.brand.slug,
                brand_origin_type=p.brand.origin_type,
                category_id=p.category_id,
                category_name=p.category.name if p.category else None,
                category_slug=p.category.slug if p.category else None,
                gender=p.gender,
                olfactory_family=p.olfactory_family,
                concentration=p.concentration,
                is_active=p.is_active,
                is_featured=p.is_featured,
                is_new_arrival=p.is_new_arrival,
                created_at=p.created_at,
                updated_at=p.updated_at,
                min_price_mxn=min_p,
                max_price_mxn=max_p,
                has_discount=has_discount,
                default_variant=ProductVariantRead.model_validate(default_variant)
                if default_variant
                else None,
                primary_image_url=primary_image.url if primary_image else None,
            )
        )

    return ProductList(
        items=result_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/{product_id}", response_model=ProductDetail)
def get_product(
    product_id: int,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> ProductDetail:
    """Get product by ID with full details (admin/staff only)."""
    product = service.products.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    return service._product_to_detail(product)


@router.patch("/{product_id}", response_model=ProductDetail)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    variants: Annotated[list[ProductVariantCreate] | None, Body()] = None,
    images: Annotated[list[dict] | None, Body()] = None,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)] = None,
    current_user: Annotated[User, Depends(require_admin_or_staff)] = None,
) -> ProductDetail:
    """Update a product with optional variants and images (admin/staff only)."""
    try:
        product = service.update_product(product_id, product_data, variants, images)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return product
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> None:
    """Delete a product (admin only)."""
    if not service.delete_product(product_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")


# --- Variant endpoints ---
@router.post(
    "/{product_id}/variants", response_model=ProductVariantRead, status_code=status.HTTP_201_CREATED
)
def create_variant(
    product_id: int,
    variant_data: ProductVariantCreate,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> ProductVariantRead:
    """Create a new variant for a product (admin/staff only)."""
    try:
        variant = service.create_variant(product_id, variant_data)
        if not variant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return variant
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.patch("/variants/{variant_id}", response_model=ProductVariantRead)
def update_variant(
    variant_id: int,
    variant_data: ProductVariantUpdate,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> ProductVariantRead:
    """Update a variant (admin/staff only)."""
    try:
        variant = service.update_variant(variant_id, variant_data)
        if not variant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variant not found")
        return variant
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.delete("/variants/{variant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_variant(
    variant_id: int,
    service: Annotated[AdminCatalogService, Depends(get_admin_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> None:
    """Delete a variant (admin only)."""
    if not service.delete_variant(variant_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variant not found")
