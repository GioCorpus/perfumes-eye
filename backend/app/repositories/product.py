from datetime import datetime
from typing import Optional

from sqlalchemy import and_, asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import Brand, Category, Product, ProductImage, ProductVariant
from app.models.product import InventorySource


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_options(self):
        return [
            selectinload(Product.brand),
            selectinload(Product.category),
            selectinload(Product.variants).selectinload(ProductVariant.inventory),
            selectinload(Product.images),
        ]

    def get_by_id(self, product_id: int) -> Optional[Product]:
        stmt = select(Product).options(*self._base_options()).where(Product.id == product_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_slug(self, slug: str) -> Optional[Product]:
        stmt = select(Product).options(*self._base_options()).where(Product.slug == slug)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_featured(self, limit: int = 8) -> list[Product]:
        stmt = (
            select(Product)
            .options(*self._base_options())
            .where(Product.is_active, Product.is_featured)
            .order_by(desc(Product.created_at))
            .limit(limit)
        )
        return self.db.execute(stmt).scalars().all()

    def get_new_arrivals(self, limit: int = 8) -> list[Product]:
        stmt = (
            select(Product)
            .options(*self._base_options())
            .where(Product.is_active, Product.is_new_arrival)
            .order_by(desc(Product.created_at))
            .limit(limit)
        )
        return self.db.execute(stmt).scalars().all()

    def get_by_gender(self, gender: str, limit: int = 8) -> list[Product]:
        stmt = (
            select(Product)
            .options(*self._base_options())
            .where(Product.is_active, Product.gender == gender)
            .order_by(desc(Product.is_featured), desc(Product.created_at))
            .limit(limit)
        )
        return self.db.execute(stmt).scalars().all()

    def get_related(
        self, product_id: int, category_id: Optional[int], brand_id: int, limit: int = 4
    ) -> list[Product]:
        stmt = (
            select(Product)
            .options(*self._base_options())
            .where(
                Product.is_active,
                Product.id != product_id,
            )
        )
        conditions = []
        if category_id:
            conditions.append(Product.category_id == category_id)
        conditions.append(Product.brand_id == brand_id)
        stmt = stmt.where(or_(*conditions))
        stmt = stmt.order_by(desc(Product.is_featured), desc(Product.created_at)).limit(limit)
        return self.db.execute(stmt).scalars().all()

    def create(self, product: Product) -> Product:
        self.db.add(product)
        self.db.flush()
        self.db.refresh(product)
        return product

    def update(self, product: Product, data: dict) -> Product:
        for key, value in data.items():
            if hasattr(product, key) and value is not None:
                setattr(product, key, value)
        self.db.flush()
        self.db.refresh(product)
        return product

    def delete(self, product_id: int) -> bool:
        product = self.get_by_id(product_id)
        if product:
            self.db.delete(product)
            self.db.flush()
            return True
        return False

    # --- Admin methods ---
    def create_product_with_details(
        self,
        product_data: dict,
        variants_data: list[dict] | None = None,
        images_data: list[dict] | None = None,
    ) -> Product:
        """Create product with variants and images."""
        from app.models import Product

        product = Product(**product_data)
        self.db.add(product)
        self.db.flush()

        if variants_data:
            for i, variant_data in enumerate(variants_data):
                variant = ProductVariant(
                    product_id=product.id,
                    **variant_data,
                )
                if variant.is_default:
                    # Ensure only one default per product
                    for existing in product.variants:
                        if existing.is_default:
                            existing.is_default = False
                elif i == 0 and not any(v.is_default for v in product.variants):
                    variant.is_default = True

                self.db.add(variant)
                self.db.flush()

                # Create inventory record for variant
                from app.models import Inventory

                inventory = Inventory(
                    variant_id=variant.id,
                    stock_on_hand=variant.stock_on_hand,
                    available_quantity=variant.stock_on_hand,
                    created_at=datetime.utcnow().isoformat() + "Z",
                    updated_at=datetime.utcnow().isoformat() + "Z",
                )
                self.db.add(inventory)

        if images_data:
            for i, image_data in enumerate(images_data):
                image = ProductImage(
                    product_id=product.id,
                    **image_data,
                )
                if image.is_primary and i == 0:
                    # Ensure only one primary per product
                    for existing in product.images:
                        if existing.is_primary:
                            existing.is_primary = False
                self.db.add(image)

        self.db.flush()
        self.db.refresh(product)
        return product

    def update_product_with_details(
        self,
        product_id: int,
        product_data: dict,
        variants_data: list[dict] | None = None,
        images_data: list[dict] | None = None,
    ) -> Optional[Product]:
        """Update product with optional variants and images."""
        product = self.get_by_id(product_id)
        if not product:
            return None

        # Update product fields
        for key, value in product_data.items():
            if hasattr(product, key) and value is not None:
                setattr(product, key, value)

        product.updated_at = datetime.utcnow().isoformat() + "Z"

        # Handle variants if provided
        if variants_data is not None:
            # For simplicity, we'll replace all variants
            # In production, you'd want more granular updates
            for variant in product.variants:
                self.db.delete(variant)
            self.db.flush()

            for i, variant_data in enumerate(variants_data):
                variant = ProductVariant(
                    product_id=product.id,
                    **variant_data,
                )
                if variant.is_default:
                    for existing in product.variants:
                        if existing.is_default:
                            existing.is_default = False
                elif i == 0 and not any(v.is_default for v in product.variants):
                    variant.is_default = True
                self.db.add(variant)
                self.db.flush()

                from app.models import Inventory

                inventory = Inventory(
                    variant_id=variant.id,
                    stock_on_hand=variant.stock_on_hand,
                    available_quantity=variant.stock_on_hand,
                    created_at=datetime.utcnow().isoformat() + "Z",
                    updated_at=datetime.utcnow().isoformat() + "Z",
                )
                self.db.add(inventory)

        # Handle images if provided
        if images_data is not None:
            for image in product.images:
                self.db.delete(image)
            self.db.flush()

            for i, image_data in enumerate(images_data):
                image = ProductImage(
                    product_id=product.id,
                    **image_data,
                )
                if image.is_primary and i == 0:
                    for existing in product.images:
                        if existing.is_primary:
                            existing.is_primary = False
                self.db.add(image)

        self.db.flush()
        self.db.refresh(product)
        return product

    def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: Optional[dict] = None,
        sort: str = "featured",
    ) -> tuple[list[Product], int]:
        stmt = select(Product).options(*self._base_options())
        count_stmt = select(func.count(Product.id))

        if filters:
            stmt, count_stmt = self._apply_filters(stmt, count_stmt, filters)

        stmt = self._apply_sorting(stmt, sort)
        total = self.db.execute(count_stmt).scalar() or 0
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        items = self.db.execute(stmt).scalars().all()
        return items, total

    def _apply_filters(self, stmt, count_stmt, filters: dict):
        conditions = []

        if filters.get("q"):
            search = f"%{filters['q'].lower()}%"
            conditions.append(
                or_(
                    Product.name.ilike(search),
                    Product.description.ilike(search),
                    Product.short_description.ilike(search),
                )
            )

        if filters.get("origin_type"):
            stmt = stmt.join(Brand)
            count_stmt = count_stmt.join(Brand)
            conditions.append(Brand.origin_type == filters["origin_type"])

        if filters.get("brand"):
            stmt = stmt.join(Brand)
            count_stmt = count_stmt.join(Brand)
            conditions.append(Brand.slug == filters["brand"])

        if filters.get("category"):
            stmt = stmt.join(Category)
            count_stmt = count_stmt.join(Category)
            conditions.append(Category.slug == filters["category"])

        if filters.get("gender"):
            conditions.append(Product.gender == filters["gender"])

        if filters.get("olfactory_family"):
            conditions.append(Product.olfactory_family == filters["olfactory_family"])

        if filters.get("inventory_source"):
            stmt = stmt.join(ProductVariant)
            count_stmt = count_stmt.join(ProductVariant)
            conditions.append(
                ProductVariant.inventory_source == InventorySource(filters["inventory_source"])
            )

        if filters.get("min_price") is not None:
            stmt = stmt.join(ProductVariant)
            count_stmt = count_stmt.join(ProductVariant)
            conditions.append(ProductVariant.price_mxn >= filters["min_price"])

        if filters.get("max_price") is not None:
            if "ProductVariant" not in str(stmt):
                stmt = stmt.join(ProductVariant)
                count_stmt = count_stmt.join(ProductVariant)
            conditions.append(ProductVariant.price_mxn <= filters["max_price"])

        if filters.get("is_featured") is not None:
            conditions.append(Product.is_featured == filters["is_featured"])

        if filters.get("is_new_arrival") is not None:
            conditions.append(Product.is_new_arrival == filters["is_new_arrival"])

        conditions.append(Product.is_active)

        if conditions:
            stmt = stmt.where(and_(*conditions))
            count_stmt = count_stmt.where(and_(*conditions))

        return stmt, count_stmt

    def _apply_sorting(self, stmt, sort: str):
        if sort == "price_asc":
            stmt = stmt.join(ProductVariant).order_by(asc(ProductVariant.price_mxn))
        elif sort == "price_desc":
            stmt = stmt.join(ProductVariant).order_by(desc(ProductVariant.price_mxn))
        elif sort == "newest":
            stmt = stmt.order_by(desc(Product.created_at))
        elif sort == "name_asc":
            stmt = stmt.order_by(asc(Product.name))
        elif sort == "name_desc":
            stmt = stmt.order_by(desc(Product.name))
        else:  # featured
            stmt = stmt.order_by(desc(Product.is_featured), desc(Product.created_at))
        return stmt
