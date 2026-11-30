from datetime import UTC, datetime, timedelta
from typing import Optional

from sqlalchemy import and_, delete, func, select, update
from sqlalchemy.orm import Session, selectinload

from app.models import Cart, CartItem, CartStatus, Product, ProductVariant


class CartRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_options(self):
        return [
            selectinload(Cart.items)
            .selectinload(CartItem.variant)
            .selectinload(ProductVariant.inventory),
            selectinload(Cart.items)
            .selectinload(CartItem.variant)
            .selectinload(ProductVariant.product)
            .selectinload(Product.brand),
            selectinload(Cart.items)
            .selectinload(CartItem.variant)
            .selectinload(ProductVariant.product)
            .selectinload(Product.images),
        ]

    def get_by_session_token(self, session_token: str) -> Optional[Cart]:
        stmt = (
            select(Cart)
            .options(*self._base_options())
            .where(and_(Cart.session_token == session_token, Cart.status == CartStatus.ACTIVE))
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_user_id(self, user_id: int) -> Optional[Cart]:
        stmt = (
            select(Cart)
            .options(*self._base_options())
            .where(and_(Cart.user_id == user_id, Cart.status == CartStatus.ACTIVE))
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_id(self, cart_id: int) -> Optional[Cart]:
        stmt = select(Cart).options(*self._base_options()).where(Cart.id == cart_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(
        self, session_token: str, user_id: Optional[int] = None, expires_days: int = 30
    ) -> Cart:
        now = datetime.now(UTC)
        expires_at = now + timedelta(days=expires_days)

        cart = Cart(
            session_token=session_token,
            user_id=user_id,
            status=CartStatus.ACTIVE,
            expires_at=expires_at.isoformat(),
            created_at=now.isoformat(),
            updated_at=now.isoformat(),
        )
        self.db.add(cart)
        self.db.flush()
        self.db.refresh(cart)
        return cart

    def update_status(self, cart_id: int, status: CartStatus) -> Optional[Cart]:
        cart = self.get_by_id(cart_id)
        if cart:
            cart.status = status
            cart.updated_at = datetime.now(UTC).isoformat()
            self.db.flush()
            self.db.refresh(cart)
        return cart

    def update_expires_at(self, cart_id: int, expires_days: int = 30) -> Optional[Cart]:
        cart = self.get_by_id(cart_id)
        if cart:
            expires_at = datetime.now(UTC) + timedelta(days=expires_days)
            cart.expires_at = expires_at.isoformat()
            cart.updated_at = datetime.now(UTC).isoformat()
            self.db.flush()
            self.db.refresh(cart)
        return cart

    def associate_user(self, cart_id: int, user_id: int) -> Optional[Cart]:
        cart = self.get_by_id(cart_id)
        if cart:
            cart.user_id = user_id
            cart.updated_at = datetime.now(UTC).isoformat()
            self.db.flush()
            self.db.refresh(cart)
        return cart

    def get_item(self, cart_id: int, variant_id: int) -> Optional[CartItem]:
        stmt = select(CartItem).where(
            and_(CartItem.cart_id == cart_id, CartItem.variant_id == variant_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_item_by_id(self, item_id: int) -> Optional[CartItem]:
        stmt = select(CartItem).where(CartItem.id == item_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def add_item(
        self,
        cart_id: int,
        variant_id: int,
        quantity: int,
        unit_price_snapshot_mxn: int,
    ) -> CartItem:
        now = datetime.now(UTC).isoformat()
        item = CartItem(
            cart_id=cart_id,
            variant_id=variant_id,
            quantity=quantity,
            unit_price_snapshot_mxn=unit_price_snapshot_mxn,
            created_at=now,
            updated_at=now,
        )
        self.db.add(item)
        self.db.flush()
        self.db.refresh(item)
        return item

    def update_item_quantity(self, item_id: int, quantity: int) -> Optional[CartItem]:
        item = self.get_item_by_id(item_id)
        if item:
            item.quantity = quantity
            item.updated_at = datetime.now(UTC).isoformat()
            self.db.flush()
            self.db.refresh(item)
        return item

    def remove_item(self, item_id: int) -> bool:
        item = self.get_item_by_id(item_id)
        if item:
            self.db.delete(item)
            self.db.flush()
            return True
        return False

    def clear_cart(self, cart_id: int) -> bool:
        stmt = delete(CartItem).where(CartItem.cart_id == cart_id)
        result = self.db.execute(stmt)
        self.db.flush()
        return result.rowcount > 0

    def get_item_count(self, cart_id: int) -> int:
        stmt = select(func.count(CartItem.id)).where(CartItem.cart_id == cart_id)
        return self.db.execute(stmt).scalar() or 0

    def get_total_quantity(self, cart_id: int) -> int:
        stmt = select(func.sum(CartItem.quantity)).where(CartItem.cart_id == cart_id)
        return self.db.execute(stmt).scalar() or 0

    def cleanup_expired_carts(self) -> int:
        now = datetime.now(UTC).isoformat()
        stmt = (
            update(Cart)
            .where(and_(Cart.status == CartStatus.ACTIVE, Cart.expires_at < now))
            .values(status=CartStatus.EXPIRED, updated_at=now)
        )
        result = self.db.execute(stmt)
        self.db.flush()
        return result.rowcount

    def merge_carts(self, user_cart_id: int, guest_cart_id: int) -> Optional[Cart]:
        """Merge guest cart into user cart. Returns the merged user cart."""
        user_cart = self.get_by_id(user_cart_id)
        guest_cart = self.get_by_id(guest_cart_id)

        if not user_cart or not guest_cart:
            return user_cart

        # For each item in guest cart, add to user cart or update quantity
        for guest_item in guest_cart.items:
            existing = self.get_item(user_cart_id, guest_item.variant_id)
            if existing:
                existing.quantity += guest_item.quantity
                existing.updated_at = datetime.now(UTC).isoformat()
            else:
                self.add_item(
                    cart_id=user_cart_id,
                    variant_id=guest_item.variant_id,
                    quantity=guest_item.quantity,
                    unit_price_snapshot_mxn=guest_item.unit_price_snapshot_mxn,
                )

        # Mark guest cart as converted
        guest_cart.status = CartStatus.CONVERTED
        guest_cart.updated_at = datetime.now(UTC).isoformat()

        self.db.flush()
        self.db.refresh(user_cart)
        return user_cart
