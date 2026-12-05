from __future__ import annotations

import urllib.parse
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from app.core.config import settings
from app.models.cart import Cart
from app.models.order import Order
from app.models.product import ProductVariant
from app.models.whatsapp_lead import WhatsAppLead, WhatsAppLeadSource
from app.repositories.whatsapp_repository import WhatsAppRepository

if TYPE_CHECKING:
    from sqlalchemy.orm import Session


class WhatsAppService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = WhatsAppRepository(db)

    def _now_iso(self) -> str:
        return datetime.now(UTC).isoformat().replace("+00:00", "Z")

    def _generate_lead_code(self) -> str:
        now = datetime.now(UTC)
        date_str = now.strftime("%Y%m%d")
        from sqlalchemy import func, select

        from app.models.whatsapp_lead import WhatsAppLead

        stmt = select(func.count(WhatsAppLead.id)).where(
            WhatsAppLead.lead_code.like(f"WA-{date_str}-%")
        )
        count = self.db.execute(stmt).scalar() or 0
        return f"WA-{date_str}-{count + 1:04d}"

    def _build_items_snapshot(self, items: list[dict]) -> list[dict]:
        snapshot = []
        for item in items:
            variant = self.db.get(ProductVariant, item["variant_id"])
            if not variant or not variant.product:
                continue
            snapshot.append(
                {
                    "variant_id": variant.id,
                    "sku": variant.sku,
                    "name": variant.name,
                    "size_ml": variant.size_ml,
                    "is_tester": variant.is_tester,
                    "product_name": variant.product.name,
                    "product_slug": variant.product.slug,
                    "brand_name": variant.product.brand.name if variant.product.brand else "",
                    "quantity": item["quantity"],
                    "unit_price_mxn": item["unit_price_mxn"],
                    "line_total_mxn": item["unit_price_mxn"] * item["quantity"],
                    "inventory_source": item["inventory_source"],
                    "lead_time_days": item.get("lead_time_days"),
                }
            )
        return snapshot

    def _format_price_mxn(self, amount_cents: int) -> str:
        return f"${amount_cents / 100:,.2f} MXN"

    def _get_availability_text(self, inventory_source: str, lead_time_days: int | None) -> str:
        if inventory_source == "OWN_STOCK":
            return "Envio inmediato"
        elif inventory_source == "SUPPLIER_STOCK":
            days = lead_time_days or 7
            return f"Bajo pedido · Tiempo estimado: {days} dias"
        elif inventory_source == "MADE_TO_ORDER":
            days = lead_time_days or 14
            return f"Hecho a pedido · Tiempo estimado: {days} dias"
        return "Consultar disponibilidad"

    def _build_whatsapp_message(
        self,
        items_snapshot: list[dict],
        subtotal_mxn: int,
        customer_name: str | None = None,
        postal_code: str | None = None,
        lead_code: str | None = None,
        order_number: str | None = None,
    ) -> str:
        lines = []
        lines.append(f"[Brand] *{settings.WHATSAPP_BRAND_NAME} - Consulta de pedido*")
        lines.append("")
        if customer_name:
            lines.append(f"Cliente: {customer_name}")
        if postal_code:
            lines.append(f"Codigo postal: {postal_code}")
        if lead_code:
            lines.append(f"Referencia: {lead_code}")
        if order_number:
            lines.append(f"Orden: {order_number}")
        lines.append("")
        lines.append("Productos:")
        for idx, item in enumerate(items_snapshot, 1):
            variant_name = item["name"]
            if item["size_ml"]:
                variant_name += f" ({item["size_ml"]} ml)"
            if item["is_tester"]:
                variant_name += " (Tester)"
            lines.append(f"{idx}. {item["product_name"]} - {variant_name}")
            lines.append(f"   Marca: {item["brand_name"]} | SKU: {item["sku"]}")
            lines.append(
                f"   Cantidad: {item["quantity"]} x {self._format_price_mxn(item["unit_price_mxn"])} = {self._format_price_mxn(item["line_total_mxn"])}"
            )
            availability = self._get_availability_text(
                item["inventory_source"], item.get("lead_time_days")
            )
            lines.append(f"   Disponibilidad: {availability}")
            lines.append("")
        lines.append(f"Subtotal: {self._format_price_mxn(subtotal_mxn)}")
        lines.append("")
        lines.append("Quieres continuar con tu compra o tienes alguna duda? Estamos para ayudarte.")
        lines.append("")
        lines.append(f"_{settings.WHATSAPP_BRAND_NAME}_")
        return "\n".join(lines)

    def _extract_cart_items(self, cart: Cart) -> list[dict]:
        items = []
        for cart_item in cart.items:
            if cart_item.variant and cart_item.variant.is_active:
                items.append(
                    {
                        "variant_id": cart_item.variant_id,
                        "quantity": cart_item.quantity,
                        "unit_price_mxn": cart_item.unit_price_snapshot_mxn,
                        "inventory_source": cart_item.variant.inventory_source.value,
                        "lead_time_days": cart_item.variant.lead_time_days,
                    }
                )
        return items

    def _extract_order_items(self, order: Order) -> list[dict]:
        items = []
        for order_item in order.items:
            if order_item.variant and order_item.variant.is_active:
                items.append(
                    {
                        "variant_id": order_item.variant_id,
                        "quantity": order_item.quantity,
                        "unit_price_mxn": order_item.unit_price_mxn,
                        "inventory_source": order_item.inventory_source,
                        "lead_time_days": order_item.lead_time_days,
                    }
                )
        return items

    def create_handoff_from_cart(
        self,
        cart: Cart,
        customer_name: str | None = None,
        customer_phone: str | None = None,
        postal_code: str | None = None,
    ) -> tuple[WhatsAppLead, str]:
        items = self._extract_cart_items(cart)
        if not items:
            raise ValueError("El carrito esta vacio o no tiene items validos")
        items_snapshot = self._build_items_snapshot(items)
        subtotal_mxn = sum(item["line_total_mxn"] for item in items_snapshot)
        lead_code = self._generate_lead_code()
        message = self._build_whatsapp_message(
            items_snapshot=items_snapshot,
            subtotal_mxn=subtotal_mxn,
            customer_name=customer_name,
            postal_code=postal_code,
            lead_code=lead_code,
        )
        lead = self.repo.create(
            lead_code=lead_code,
            source_context=WhatsAppLeadSource.CART,
            items_snapshot={"items": items_snapshot},
            subtotal_mxn=subtotal_mxn,
            generated_message=message,
            customer_name=customer_name,
            customer_phone=customer_phone,
            postal_code=postal_code,
            cart_id=cart.id,
        )
        return lead, message

    def create_handoff_from_order(
        self,
        order: Order,
        customer_name: str | None = None,
        customer_phone: str | None = None,
        postal_code: str | None = None,
    ) -> tuple[WhatsAppLead, str]:
        items = self._extract_order_items(order)
        if not items:
            raise ValueError("La orden no tiene items validos")
        items_snapshot = self._build_items_snapshot(items)
        subtotal_mxn = sum(item["line_total_mxn"] for item in items_snapshot)
        lead_code = self._generate_lead_code()
        message = self._build_whatsapp_message(
            items_snapshot=items_snapshot,
            subtotal_mxn=subtotal_mxn,
            customer_name=customer_name or order.customer_name,
            postal_code=postal_code or order.shipping_postal_code,
            lead_code=lead_code,
            order_number=order.order_number,
        )
        lead = self.repo.create(
            lead_code=lead_code,
            source_context=WhatsAppLeadSource.ORDER_CONFIRMATION,
            items_snapshot={"items": items_snapshot},
            subtotal_mxn=subtotal_mxn,
            generated_message=message,
            customer_name=customer_name or order.customer_name,
            customer_phone=customer_phone or order.customer_phone,
            postal_code=postal_code or order.shipping_postal_code,
            order_id=order.id,
        )
        return lead, message

    def create_handoff_from_product(
        self,
        variant_id: int,
        quantity: int,
        customer_name: str | None = None,
        customer_phone: str | None = None,
        postal_code: str | None = None,
    ) -> tuple[WhatsAppLead, str]:
        variant = self.db.get(ProductVariant, variant_id)
        if not variant or not variant.is_active or not variant.product:
            raise ValueError("Variante de producto no encontrada o inactiva")
        items = [
            {
                "variant_id": variant.id,
                "quantity": quantity,
                "unit_price_mxn": variant.price_mxn,
                "inventory_source": variant.inventory_source.value,
                "lead_time_days": variant.lead_time_days,
            }
        ]
        items_snapshot = self._build_items_snapshot(items)
        subtotal_mxn = sum(item["line_total_mxn"] for item in items_snapshot)
        lead_code = self._generate_lead_code()
        message = self._build_whatsapp_message(
            items_snapshot=items_snapshot,
            subtotal_mxn=subtotal_mxn,
            customer_name=customer_name,
            postal_code=postal_code,
            lead_code=lead_code,
        )
        lead = self.repo.create(
            lead_code=lead_code,
            source_context=WhatsAppLeadSource.PRODUCT_DETAIL,
            items_snapshot={"items": items_snapshot},
            subtotal_mxn=subtotal_mxn,
            generated_message=message,
            customer_name=customer_name,
            customer_phone=customer_phone,
            postal_code=postal_code,
        )
        return lead, message

    def create_handoff_from_floating_concierge(
        self,
        customer_name: str | None = None,
        customer_phone: str | None = None,
        postal_code: str | None = None,
    ) -> tuple[WhatsAppLead, str]:
        lead_code = self._generate_lead_code()
        message = self._build_whatsapp_message(
            items_snapshot=[],
            subtotal_mxn=0,
            customer_name=customer_name,
            postal_code=postal_code,
            lead_code=lead_code,
        )
        lead = self.repo.create(
            lead_code=lead_code,
            source_context=WhatsAppLeadSource.FLOATING_CONCIERGE,
            items_snapshot={"items": []},
            subtotal_mxn=0,
            generated_message=message,
            customer_name=customer_name,
            customer_phone=customer_phone,
            postal_code=postal_code,
        )
        return lead, message

    def build_whatsapp_url(self, message: str) -> str:
        encoded_message = urllib.parse.quote(message)
        return f"https://wa.me/{settings.WHATSAPP_BUSINESS_PHONE}?text={encoded_message}"
