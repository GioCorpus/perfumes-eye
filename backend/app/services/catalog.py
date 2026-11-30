from typing import Optional

from sqlalchemy.orm import Session

from app.repositories import BrandRepository, CategoryRepository, ProductRepository
from app.schemas import (
    BrandList,
    BrandRead,
    CategoryList,
    CategoryRead,
    CategoryTree,
    ProductDetail,
    ProductFilterParams,
    ProductList,
    ProductRead,
)


class CatalogService:
    def __init__(self, db: Session):
        self.db = db
        self.brands = BrandRepository(db)
        self.categories = CategoryRepository(db)
        self.products = ProductRepository(db)

    # --- Brands ---
    def get_brand(self, slug: str) -> Optional[BrandRead]:
        brand = self.brands.get_by_slug(slug)
        if brand:
            return BrandRead.model_validate(brand)
        return None

    def list_brands(
        self,
        page: int = 1,
        page_size: int = 20,
        origin_type: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> BrandList:
        items, total = self.brands.get_all(page, page_size, origin_type, is_active)
        return BrandList(
            items=[BrandRead.model_validate(b) for b in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )

    # --- Categories ---
    def get_category(self, slug: str) -> Optional[CategoryRead]:
        cat = self.categories.get_by_slug(slug)
        if cat:
            return CategoryRead.model_validate(cat)
        return None

    def list_categories(
        self,
        page: int = 1,
        page_size: int = 20,
        parent_id: Optional[int] = None,
        gender: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> CategoryList:
        items, total = self.categories.get_all(page, page_size, parent_id, gender, is_active)
        return CategoryList(
            items=[CategoryRead.model_validate(c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )

    def get_category_tree(self, parent_id: Optional[int] = None) -> list[CategoryTree]:
        cats = self.categories.get_tree(parent_id)
        return [self._build_category_tree(c) for c in cats]

    def _build_category_tree(self, cat) -> CategoryTree:
        children = self.categories.get_children(cat.id)
        return CategoryTree(
            **CategoryRead.model_validate(cat).model_dump(),
            children=[self._build_category_tree(c) for c in children],
        )

    # --- Products ---
    def get_product(self, slug: str) -> Optional[ProductDetail]:
        product = self.products.get_by_slug(slug)
        if not product:
            return None
        return self._product_to_detail(product)

    def get_product_by_id(self, product_id: int) -> Optional[ProductDetail]:
        product = self.products.get_by_id(product_id)
        if not product:
            return None
        return self._product_to_detail(product)

    def list_products(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: Optional[ProductFilterParams] = None,
        sort: str = "featured",
    ) -> ProductList:
        filter_dict = filters.model_dump(exclude_none=True) if filters else None
        items, total = self.products.get_all(page, page_size, filter_dict, sort)
        return ProductList(
            items=[self._product_to_read(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )

    def get_featured(self, limit: int = 8) -> list[ProductRead]:
        items = self.products.get_featured(limit)
        return [self._product_to_read(p) for p in items]

    def get_new_arrivals(self, limit: int = 8) -> list[ProductRead]:
        items = self.products.get_new_arrivals(limit)
        return [self._product_to_read(p) for p in items]

    def get_by_gender(self, gender: str, limit: int = 8) -> list[ProductRead]:
        items = self.products.get_by_gender(gender, limit)
        return [self._product_to_read(p) for p in items]

    def get_related(self, product_id: int, limit: int = 4) -> list[ProductRead]:
        product = self.products.get_by_id(product_id)
        if not product:
            return []
        items = self.products.get_related(product_id, product.category_id, product.brand_id, limit)
        return [self._product_to_read(p) for p in items]

    # --- Helpers ---
    def _product_to_read(self, product) -> ProductRead:
        default_variant = next(
            (v for v in product.variants if v.is_default),
            product.variants[0] if product.variants else None,
        )
        primary_image = next(
            (img for img in product.images if img.is_primary),
            product.images[0] if product.images else None,
        )
        prices = [v.price_mxn for v in product.variants if v.is_active]
        min_price = min(prices) if prices else 0
        max_price = max(prices) if prices else 0
        has_discount = any(
            v.compare_at_price_mxn and v.compare_at_price_mxn > v.price_mxn
            for v in product.variants
        )

        return ProductRead(
            id=product.id,
            name=product.name,
            slug=product.slug,
            short_description=product.short_description,
            brand_id=product.brand_id,
            brand_name=product.brand.name,
            brand_slug=product.brand.slug,
            brand_origin_type=product.brand.origin_type,
            category_id=product.category_id,
            category_name=product.category.name if product.category else None,
            category_slug=product.category.slug if product.category else None,
            gender=product.gender,
            olfactory_family=product.olfactory_family,
            concentration=product.concentration,
            is_active=product.is_active,
            is_featured=product.is_featured,
            is_new_arrival=product.is_new_arrival,
            created_at=product.created_at,
            updated_at=product.updated_at,
            min_price_mxn=min_price,
            max_price_mxn=max_price,
            has_discount=has_discount,
            default_variant=default_variant,
            primary_image_url=primary_image.url if primary_image else None,
        )

    def _product_to_detail(self, product) -> ProductDetail:
        base = self._product_to_read(product)
        return ProductDetail(
            **base.model_dump(),
            description=product.description,
            top_notes=product.top_notes,
            heart_notes=product.heart_notes,
            base_notes=product.base_notes,
            meta_title=product.meta_title,
            meta_description=product.meta_description,
            variants=[v for v in product.variants if v.is_active],
            images=product.images,
        )
