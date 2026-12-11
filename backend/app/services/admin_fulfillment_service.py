from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.orm import Session

from app.models import Order, OrderStatus
from app.models.shipment import Shipment, ShipmentStatus
from app.repositories.admin_order_repository import AdminOrderRepository

if TYPE_CHECKING:
    pass


class AdminFulfillmentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AdminOrderRepository(db)

    def list_orders(
        self,
        page: int = 1,
        page_size: int = 20,
        status: OrderStatus | None = None,
        payment_status: str | None = None,
        origin_type: str | None = None,
        q: str | None = None,
    ) -> tuple[list[Order], int]:
        from app.models import PaymentStatus

        payment_status_enum = None
        if payment_status:
            payment_status_enum = PaymentStatus(payment_status)

        return self.repo.list_orders(
            page=page,
            page_size=page_size,
            status=status,
            payment_status=payment_status_enum,
            origin_type=origin_type,
            q=q,
        )

    def get_order_detail(self, order_id: int) -> Order | None:
        return self.repo.get_order_by_id(order_id)

    def update_order_status(
        self,
        order_id: int,
        new_status: OrderStatus,
        actor_user_id: int | None,
        notes: str | None = None,
    ) -> Order | None:
        # Valid state transitions
        valid_transitions = {
            OrderStatus.PENDING_PAYMENT: [OrderStatus.PAID, OrderStatus.CANCELLED],
            OrderStatus.PAID: [OrderStatus.PREPARING, OrderStatus.CANCELLED, OrderStatus.REFUNDED],
            OrderStatus.PREPARING: [OrderStatus.FULFILLED, OrderStatus.CANCELLED],
            OrderStatus.FULFILLED: [OrderStatus.REFUNDED],
            OrderStatus.CANCELLED: [],
            OrderStatus.REFUNDED: [],
        }

        order = self.repo.get_order_by_id(order_id)
        if not order:
            return None

        if new_status not in valid_transitions.get(order.status, []):
            raise ValueError(f"Invalid status transition from {order.status} to {new_status}")

        # Handle stock restoration on cancellation
        if new_status == OrderStatus.CANCELLED and order.status in [
            OrderStatus.PENDING_PAYMENT,
            OrderStatus.PAID,
            OrderStatus.PREPARING,
        ]:
            self.repo.restore_stock_on_cancellation(order, actor_user_id)

        return self.repo.update_order_status(order_id, new_status, actor_user_id, notes)

    def create_shipment(
        self,
        order_id: int,
        carrier_name: str,
        tracking_number: str,
        tracking_url: str | None,
        service_type: str | None,
        notes: str | None,
        actor_user_id: int | None,
    ) -> Shipment | None:
        order = self.repo.get_order_by_id(order_id)
        if not order:
            return None

        if order.status not in [OrderStatus.PAID, OrderStatus.PREPARING]:
            raise ValueError(f"Cannot create shipment for order in status {order.status}")

        return self.repo.create_shipment(
            order_id=order_id,
            carrier_name=carrier_name,
            tracking_number=tracking_number,
            tracking_url=tracking_url,
            service_type=service_type,
            notes=notes,
            actor_user_id=actor_user_id,
        )

    def update_shipment(
        self,
        shipment_id: int,
        status: ShipmentStatus | None = None,
        tracking_url: str | None = None,
        shipped_at: str | None = None,
        delivered_at: str | None = None,
        notes: str | None = None,
    ) -> Shipment | None:
        return self.repo.update_shipment(
            shipment_id=shipment_id,
            status=status,
            tracking_url=tracking_url,
            shipped_at=shipped_at,
            delivered_at=delivered_at,
            notes=notes,
        )

    def convert_whatsapp_lead_to_order(
        self,
        lead_id: int,
        order_id: int,
        actor_user_id: int | None,
        notes: str | None = None,
    ) -> Order | None:
        from app.models.whatsapp_lead import WhatsAppLead, WhatsAppLeadStatus

        lead = self.db.get(WhatsAppLead, lead_id)
        if not lead:
            return None

        if lead.status == WhatsAppLeadStatus.CONVERTED:
            raise ValueError("Lead already converted")

        order = self.repo.get_order_by_id(order_id)
        if not order:
            return None

        lead.order_id = order_id
        lead.status = WhatsAppLeadStatus.CONVERTED
        if notes:
            lead.admin_notes = notes
        lead.updated_at = self.repo._now_iso()

        self.db.flush()
        return order
