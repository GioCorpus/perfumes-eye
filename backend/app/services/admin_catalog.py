from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Inventory, ProductVariant
from app.repositories import (
    BrandRepository,
    CategoryRepository,
    ProductRepository,
)
from app.schemas import (
    BrandCreate,
    BrandRead,
    BrandUpdate,
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    ProductCreate,
    ProductDetail,
    ProductRead,
    ProductUpdate,
    ProductVariantCreate,
    ProductVariantRead,
    ProductVariantUpdate,
)


class AdminCatalogService:
    def __init__(self, db: Session):
        self.db = db
        self.brands = BrandRepository(db)
        self.categories = CategoryRepository(db)
        self.products = ProductRepository(db)

    # --- Brand Admin Methods ---
    def create_brand(self, brand_data: BrandCreate) -> BrandRead:
        existing = self.brands.get_by_slug(brand_data.slug)
        if existing:
            raise ValueError(f"Brand with slug '{brand_data.slug}' already exists")

        existing = self.brands.get_by_name(brand_data.name)
        if existing:
            raise ValueError(f"Brand with name '{brand_data.name}' already exists")

        from app.models import Brand

        now = datetime.utcnow().isoformat() + "Z"
        brand = Brand(
            **brand_data.model_dump(),
            created_at=now,
            updated_at=now,
        )
        created = self.brands.create(brand)
        self.db.commit()
        return BrandRead.model_validate(created)

    def update_brand(self, brand_id: int, brand_data: BrandUpdate) -> Optional[BrandRead]:
        brand = self.brands.get_by_id(brand_id)
        if not brand:
            return None

        if brand_data.slug and brand_data.slug != brand.slug:
            existing = self.brands.get_by_slug(brand_data.slug)
            if existing:
                raise ValueError(f"Brand with slug '{brand_data.slug}' already exists")

        if brand_data.name and brand_data.name != brand.name:
            existing = self.brands.get_by_name(brand_data.name)
            if existing:
                raise ValueError(f"Brand with name '{brand_data.name}' already exists")

        update_data = brand_data.model_dump(exclude_none=True)
        update_data["updated_at"] = datetime.utcnow().isoformat() + "Z"
        updated = self.brands.update(brand, update_data)
        self.db.commit()
        return BrandRead.model_validate(updated)

    def delete_brand(self, brand_id: int) -> bool:
        brand = self.brands.get_by_id(brand_id)
        if not brand:
            return False
        result = self.brands.delete(brand_id)
        self.db.commit()
        return result

    def list_brands(
        self,
        page: int = 1,
        page_size: int = 20,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ):
        """List all brands with pagination and filters (admin)."""
        from app.schemas import BrandList, BrandRead

        items, total = self.brands.get_all(page, page_size, is_active, search)
        return BrandList(
            items=[BrandRead.model_validate(b) for b in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )

    def get_brand(self, brand_id: int) -> Optional[BrandRead]:
        """Get brand by ID (admin)."""
        brand = self.brands.get_by_id(brand_id)
        if brand:
            return BrandRead.model_validate(brand)
        return None

    # --- Category Admin Methods ---
    def create_category(self, category_data: CategoryCreate) -> CategoryRead:
        existing = self.categories.get_by_slug(category_data.slug)
        if existing:
            raise ValueError(f"Category with slug '{category_data.slug}' already exists")

        from app.models import Category

        now = datetime.utcnow().isoformat() + "Z"
        category = Category(
            **category_data.model_dump(),
            created_at=now,
            updated_at=now,
        )
        created = self.categories.create(category)
        self.db.commit()
        return CategoryRead.model_validate(created)

    def update_category(
        self, category_id: int, category_data: CategoryUpdate
    ) -> Optional[CategoryRead]:
        category = self.categories.get_by_id(category_id)
        if not category:
            return None

        if category_data.slug and category_data.slug != category.slug:
            existing = self.categories.get_by_slug(category_data.slug)
            if existing:
                raise ValueError(f"Category with slug '{category_data.slug}' already exists")

        update_data = category_data.model_dump(exclude_none=True)
        update_data["updated_at"] = datetime.utcnow().isoformat() + "Z"
        updated = self.categories.update(category, update_data)
        self.db.commit()
        return CategoryRead.model_validate(updated)

    def delete_category(self, category_id: int) -> bool:
        category = self.categories.get_by_id(category_id)
        if not category:
            return False
        result = self.categories.delete(category_id)
        self.db.commit()
        return result

    def list_categories(
        self,
        page: int = 1,
        page_size: int = 20,
        parent_id: Optional[int] = None,
        gender: Optional[str] = None,
        is_active: Optional[bool] = None,
    ):
        """List all categories with pagination and filters (admin)."""
        from app.schemas import CategoryList, CategoryRead

        # Admin sees all categories including children
        items, total = self.categories.get_all(
            page, page_size, parent_id, include_children=True, gender=gender, is_active=is_active
        )
        return CategoryList(
            items=[CategoryRead.model_validate(c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        )

    def get_category(self, category_id: int) -> Optional[CategoryRead]:
        """Get category by ID (admin)."""
        category = self.categories.get_by_id(category_id)
        if category:
            return CategoryRead.model_validate(category)
        return None

    # --- Product Admin Methods ---
    def create_product(
        self,
        product_data: ProductCreate,
        variants: list[ProductVariantCreate] | None = None,
        images: list[dict] | None = None,
    ) -> ProductDetail:
        now = datetime.utcnow().isoformat() + "Z"
        product_dict = product_data.model_dump()
        product_dict["created_at"] = now
        product_dict["updated_at"] = now

        variant_dicts = []
        if variants:
            for v in variants:
                v_dict = v.model_dump()
                v_dict["created_at"] = now
                v_dict["updated_at"] = now
                variant_dicts.append(v_dict)

        image_dicts = []
        if images:
            for i, img in enumerate(images):
                img_dict = img.copy()
                img_dict["display_order"] = img_dict.get("display_order", i)
                img_dict["is_primary"] = img_dict.get("is_primary", i == 0)
                img_dict["created_at"] = now
                image_dicts.append(img_dict)

        created = self.products.create_product_with_details(
            product_dict, variant_dicts, image_dicts
        )
        self.db.commit()

        # Reload with relationships
        loaded = self.products.get_by_id(created.id)
        return self._product_to_detail(loaded)

    def update_product(
        self,
        product_id: int,
        product_data: ProductUpdate,
        variants: list[ProductVariantCreate] | None = None,
        images: list[dict] | None = None,
    ) -> Optional[ProductDetail]:
        update_dict = product_data.model_dump(exclude_none=True)
        update_dict["updated_at"] = datetime.utcnow().isoformat() + "Z"

        variant_dicts = None
        if variants is not None:
            variant_dicts = []
            now = datetime.utcnow().isoformat() + "Z"
            for v in variants:
                v_dict = v.model_dump()
                v_dict["created_at"] = now
                v_dict["updated_at"] = now
                variant_dicts.append(v_dict)

        image_dicts = None
        if images is not None:
            image_dicts = []
            now = datetime.utcnow().isoformat() + "Z"
            for i, img in enumerate(images):
                img_dict = img.copy()
                img_dict["display_order"] = img_dict.get("display_order", i)
                img_dict["is_primary"] = img_dict.get("is_primary", i == 0)
                img_dict["created_at"] = now
                image_dicts.append(img_dict)

        updated = self.products.update_product_with_details(
            product_id, update_dict, variant_dicts, image_dicts
        )
        if not updated:
            return None

        self.db.commit()

        # Reload with relationships
        loaded = self.products.get_by_id(updated.id)
        return self._product_to_detail(loaded)

    def delete_product(self, product_id: int) -> bool:
        product = self.products.get_by_id(product_id)
        if not product:
            return False
        result = self.products.delete(product_id)
        self.db.commit()
        return result

    # --- Variant Admin Methods ---
    def create_variant(
        self, product_id: int, variant_data: ProductVariantCreate
    ) -> Optional[ProductVariantRead]:
        product = self.products.get_by_id(product_id)
        if not product:
            return None

        now = datetime.utcnow().isoformat() + "Z"
        v_dict = variant_data.model_dump()
        v_dict["product_id"] = product_id
        v_dict["created_at"] = now
        v_dict["updated_at"] = now

        # Check SKU uniqueness
        stmt = select(ProductVariant).where(ProductVariant.sku == v_dict["sku"])
        existing = self.db.execute(stmt).scalar_one_or_none()
        if existing:
            raise ValueError(f"Variant with SKU '{v_dict['sku']}' already exists")

        variant = ProductVariant(**v_dict)
        self.db.add(variant)
        self.db.flush()

        # Create inventory record
        inventory = Inventory(
            variant_id=variant.id,
            stock_on_hand=variant.stock_on_hand,
            available_quantity=variant.stock_on_hand,
            created_at=now,
            updated_at=now,
        )
        self.db.add(inventory)
        self.db.commit()
        self.db.refresh(variant)

        return ProductVariantRead.model_validate(variant)

    def update_variant(
        self, variant_id: int, variant_data: ProductVariantUpdate
    ) -> Optional[ProductVariantRead]:
        stmt = select(ProductVariant).where(ProductVariant.id == variant_id)
        variant = self.db.execute(stmt).scalar_one_or_none()
        if not variant:
            return None

        # Check SKU uniqueness if updating
        if variant_data.sku and variant_data.sku != variant.sku:
            stmt = select(ProductVariant).where(ProductVariant.sku == variant_data.sku)
            existing = self.db.execute(stmt).scalar_one_or_none()
            if existing:
                raise ValueError(f"Variant with SKU '{variant_data.sku}' already exists")

        update_data = variant_data.model_dump(exclude_none=True)
        update_data["updated_at"] = datetime.utcnow().isoformat() + "Z"

        for key, value in update_data.items():
            if hasattr(variant, key):
                setattr(variant, key, value)

        self.db.commit()
        self.db.refresh(variant)

        return ProductVariantRead.model_validate(variant)

    def delete_variant(self, variant_id: int) -> bool:
        stmt = select(ProductVariant).where(ProductVariant.id == variant_id)
        variant = self.db.execute(stmt).scalar_one_or_none()
        if not variant:
            return False

        self.db.delete(variant)
        self.db.commit()
        return True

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

        from app.schemas import ProductVariantRead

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
            default_variant=ProductVariantRead.model_validate(default_variant)
            if default_variant
            else None,
            primary_image_url=primary_image.url if primary_image else None,
        )

    def _product_to_detail(self, product) -> ProductDetail:
        base = self._product_to_read(product)

        from app.schemas import ProductImageRead, ProductVariantRead

        variants = [ProductVariantRead.model_validate(v) for v in product.variants if v.is_active]
        images = [ProductImageRead.model_validate(img) for img in product.images]

        return ProductDetail(
            **base.model_dump(),
            description=product.description,
            top_notes=product.top_notes,
            heart_notes=product.heart_notes,
            base_notes=product.base_notes,
            meta_title=product.meta_title,
            meta_description=product.meta_description,
            variants=variants,
            images=images,
        )
