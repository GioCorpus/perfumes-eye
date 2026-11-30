from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session, selectinload

from app.models import Cart, CartItem, Product, ProductVariant
from app.models.product import InventorySource
from app.repositories import CartRepository, ProductRepository
from app.schemas.cart import (
    CartItemCreate,
    CartItemRead,
    CartRead,
    CartValidationSummary,
    CartValidationWarning,
)


class CartValidationError(Exception):
    def __init__(self, message: str, variant_id: int, sku: str):
        self.message = message
        self.variant_id = variant_id
        self.sku = sku
        super().__init__(message)


class CartService:
    def __init__(self, db: Session):
        self.db = db
        self.cart_repo = CartRepository(db)
        self.product_repo = ProductRepository(db)

    def _generate_session_token(self) -> str:
        import secrets

        return secrets.token_urlsafe(32)

    def _get_or_create_cart(
        self,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> Cart:
        if session_token:
            cart = self.cart_repo.get_by_session_token(session_token)
            if cart:
                self.cart_repo.update_expires_at(cart.id)
                return cart

        if user_id:
            cart = self.cart_repo.get_by_user_id(user_id)
            if cart:
                return cart

        token = session_token or self._generate_session_token()
        return self.cart_repo.create(token, user_id)

    def _build_cart_item_read(self, item: CartItem) -> CartItemRead:
        variant = item.variant
        product = variant.product if variant else None
        brand = product.brand if product else None
        primary_image = (
            next(
                (img for img in product.images if img.is_primary),
                product.images[0] if product and product.images else None,
            )
            if product
            else None
        )
        inventory = variant.inventory if variant else None

        available_stock = 0
        if variant and variant.inventory_source == InventorySource.OWN_STOCK and inventory:
            available_stock = max(0, inventory.available_quantity)
        elif variant and variant.inventory_source in (
            InventorySource.SUPPLIER_STOCK,
            InventorySource.MADE_TO_ORDER,
        ):
            available_stock = 999

        return CartItemRead(
            id=item.id,
            cart_id=item.cart_id,
            variant_id=item.variant_id,
            quantity=item.quantity,
            unit_price_snapshot_mxn=item.unit_price_snapshot_mxn,
            created_at=datetime.fromisoformat(item.created_at.replace("Z", "+00:00"))
            if isinstance(item.created_at, str)
            else item.created_at,
            updated_at=datetime.fromisoformat(item.updated_at.replace("Z", "+00:00"))
            if isinstance(item.updated_at, str)
            else item.updated_at,
            sku=variant.sku if variant else "",
            variant_name=variant.name if variant else "",
            size_ml=variant.size_ml if variant else None,
            is_tester=variant.is_tester if variant else False,
            product_name=product.name if product else "",
            product_slug=product.slug if product else "",
            brand_name=brand.name if brand else "",
            brand_slug=brand.slug if brand else "",
            primary_image_url=primary_image.url if primary_image else None,
            inventory_source=variant.inventory_source if variant else InventorySource.OWN_STOCK,
            lead_time_days=variant.lead_time_days if variant else None,
            is_active=variant.is_active if variant else False,
            product_is_active=product.is_active if product else False,
            current_price_mxn=variant.price_mxn if variant else 0,
            available_stock=available_stock,
        )

    def _build_cart_read(self, cart: Cart) -> CartRead:
        items = [self._build_cart_item_read(item) for item in cart.items]
        return CartRead(
            id=cart.id,
            session_token=cart.session_token,
            user_id=cart.user_id,
            status=cart.status,
            expires_at=datetime.fromisoformat(cart.expires_at.replace("Z", "+00:00"))
            if isinstance(cart.expires_at, str)
            else cart.expires_at,
            created_at=datetime.fromisoformat(cart.created_at.replace("Z", "+00:00"))
            if isinstance(cart.created_at, str)
            else cart.created_at,
            updated_at=datetime.fromisoformat(cart.updated_at.replace("Z", "+00:00"))
            if isinstance(cart.updated_at, str)
            else cart.updated_at,
            items=items,
        )

    def get_cart(
        self,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> Optional[CartRead]:
        # Use _get_or_create_cart to ensure we always have a cart
        cart = self._get_or_create_cart(session_token, user_id)
        # Ensure items are loaded
        self.db.refresh(cart, ["items"])
        return self._build_cart_read(cart)

    def add_item(
        self,
        item_data: CartItemCreate,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> CartRead:
        cart = self._get_or_create_cart(session_token, user_id)

        from sqlalchemy import select

        variant = self.product_repo.db.execute(
            select(ProductVariant)
            .options(
                selectinload(ProductVariant.inventory),
                selectinload(ProductVariant.product).selectinload(Product.brand),
                selectinload(ProductVariant.product).selectinload(Product.images),
            )
            .where(ProductVariant.id == item_data.variant_id)
        ).scalar_one_or_none()

        if not variant:
            raise CartValidationError("Variante no encontrada", item_data.variant_id, "")

        if not variant.is_active:
            raise CartValidationError("La variante no está disponible", variant.id, variant.sku)

        if not variant.product.is_active:
            raise CartValidationError("El producto no está disponible", variant.id, variant.sku)

        if variant.inventory_source == InventorySource.OWN_STOCK:
            if not variant.inventory:
                raise CartValidationError("Sin inventario configurado", variant.id, variant.sku)
            available = variant.inventory.available_quantity
            existing_item = self.cart_repo.get_item(cart.id, variant.id)
            current_qty = existing_item.quantity if existing_item else 0
            requested_total = current_qty + item_data.quantity

            if requested_total > available:
                raise CartValidationError(
                    f"Stock insuficiente. Disponible: {available}, solicitado: {requested_total}",
                    variant.id,
                    variant.sku,
                )

        existing_item = self.cart_repo.get_item(cart.id, variant.id)
        if existing_item:
            new_qty = existing_item.quantity + item_data.quantity
            if variant.inventory_source == InventorySource.OWN_STOCK and variant.inventory:
                if new_qty > variant.inventory.available_quantity:
                    raise CartValidationError(
                        f"Stock insuficiente. Disponible: {variant.inventory.available_quantity}, solicitado: {new_qty}",
                        variant.id,
                        variant.sku,
                    )
            self.cart_repo.update_item_quantity(existing_item.id, new_qty)
        else:
            self.cart_repo.add_item(
                cart_id=cart.id,
                variant_id=variant.id,
                quantity=item_data.quantity,
                unit_price_snapshot_mxn=variant.price_mxn,
            )

        self.db.flush()
        # Refresh the cart to load the items relationship
        self.db.refresh(cart, ["items"])
        return self._build_cart_read(cart)

    def update_item(
        self,
        item_id: int,
        quantity: int,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> CartRead:
        cart = self._get_or_create_cart(session_token, user_id)
        item = self.cart_repo.get_item_by_id(item_id)

        if not item or item.cart_id != cart.id:
            raise CartValidationError("Ítem no encontrado en el carrito", 0, "")

        variant = item.variant

        if variant.inventory_source == InventorySource.OWN_STOCK:
            if not variant.inventory:
                raise CartValidationError("Sin inventario configurado", variant.id, variant.sku)
            if quantity > variant.inventory.available_quantity:
                raise CartValidationError(
                    f"Stock insuficiente. Disponible: {variant.inventory.available_quantity}, solicitado: {quantity}",
                    variant.id,
                    variant.sku,
                )

        self.cart_repo.update_item_quantity(item_id, quantity)
        self.db.flush()
        # Refresh the cart to load the items relationship
        self.db.refresh(cart, ["items"])
        return self._build_cart_read(cart)

    def remove_item(
        self,
        item_id: int,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> CartRead:
        cart = self._get_or_create_cart(session_token, user_id)
        item = self.cart_repo.get_item_by_id(item_id)

        if not item or item.cart_id != cart.id:
            raise CartValidationError("Ítem no encontrado en el carrito", 0, "")

        self.cart_repo.remove_item(item_id)
        self.db.flush()
        # Refresh the cart to load the items relationship
        self.db.refresh(cart, ["items"])
        return self._build_cart_read(cart)

    def validate_cart(
        self,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> CartValidationSummary:
        cart = self._get_or_create_cart(session_token, user_id)
        if not cart.items:
            return CartValidationSummary(
                immediate_items_count=0,
                backorder_items_count=0,
                subtotal_mxn=0,
                warnings=[],
                is_valid=True,
            )

        warnings = []
        immediate_count = 0
        backorder_count = 0
        subtotal = 0

        for item in cart.items:
            variant = item.variant
            product = variant.product if variant else None

            line_total = item.unit_price_snapshot_mxn * item.quantity
            subtotal += line_total

            if variant and not variant.is_active:
                warnings.append(
                    CartValidationWarning(
                        type="VARIANT_INACTIVE",
                        variant_id=variant.id,
                        sku=variant.sku,
                        message=f"La variante '{variant.sku}' ya no está disponible",
                    )
                )

            if product and not product.is_active:
                warnings.append(
                    CartValidationWarning(
                        type="PRODUCT_INACTIVE",
                        variant_id=variant.id if variant else 0,
                        sku=variant.sku if variant else "",
                        message=f"El producto '{product.name}' ya no está disponible",
                    )
                )

            if variant and item.unit_price_snapshot_mxn != variant.price_mxn:
                warnings.append(
                    CartValidationWarning(
                        type="PRICE_CHANGED",
                        variant_id=variant.id,
                        sku=variant.sku,
                        message=f"El precio ha cambiado de ${item.unit_price_snapshot_mxn/100:.2f} a ${variant.price_mxn/100:.2f} MXN",
                        current_value=variant.price_mxn,
                        requested_value=item.unit_price_snapshot_mxn,
                    )
                )

            if variant and variant.inventory_source == InventorySource.OWN_STOCK:
                if variant.inventory:
                    available = variant.inventory.available_quantity
                    if item.quantity > available:
                        warnings.append(
                            CartValidationWarning(
                                type="STOCK_LIMITED",
                                variant_id=variant.id,
                                sku=variant.sku,
                                message=f"Stock limitado: solo {available} unidades disponibles",
                                current_value=available,
                                requested_value=item.quantity,
                            )
                        )
                    immediate_count += 1
                else:
                    warnings.append(
                        CartValidationWarning(
                            type="STOCK_LIMITED",
                            variant_id=variant.id,
                            sku=variant.sku,
                            message="Sin inventario configurado",
                            current_value=0,
                            requested_value=item.quantity,
                        )
                    )
            else:
                backorder_count += 1
                if variant and variant.lead_time_days:
                    warnings.append(
                        CartValidationWarning(
                            type="BACKORDER",
                            variant_id=variant.id,
                            sku=variant.sku,
                            message=f"Bajo pedido: tiempo de entrega {variant.lead_time_days} días",
                            current_value=variant.lead_time_days,
                        )
                    )

        return CartValidationSummary(
            immediate_items_count=immediate_count,
            backorder_items_count=backorder_count,
            subtotal_mxn=subtotal,
            warnings=warnings,
            is_valid=len(
                [
                    w
                    for w in warnings
                    if w.type in ("STOCK_LIMITED", "VARIANT_INACTIVE", "PRODUCT_INACTIVE")
                ]
            )
            == 0,
        )

    def merge_guest_cart(
        self,
        guest_session_token: str,
        user_id: int,
    ) -> CartRead:
        guest_cart = self.cart_repo.get_by_session_token(guest_session_token)
        if not guest_cart:
            user_cart = self.cart_repo.get_by_user_id(user_id)
            if user_cart:
                return self._build_cart_read(user_cart)
            return self.get_cart(user_id=user_id)

        user_cart = self.cart_repo.get_by_user_id(user_id)
        if not user_cart:
            self.cart_repo.associate_user(guest_cart.id, user_id)
            self.db.flush()
            guest_cart = self.cart_repo.get_by_id(guest_cart.id)
            return self._build_cart_read(guest_cart)

        merged = self.cart_repo.merge_carts(user_cart.id, guest_cart.id)
        self.db.flush()
        # Refresh the merged cart to load the items relationship
        self.db.refresh(merged, ["items"])
        return self._build_cart_read(merged)

    def clear_cart(
        self,
        session_token: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> CartRead:
        cart = self._get_or_create_cart(session_token, user_id)
        self.cart_repo.clear_cart(cart.id)
        self.db.flush()
        # Refresh the cart to load the items relationship
        self.db.refresh(cart, ["items"])
        return self._build_cart_read(cart)
