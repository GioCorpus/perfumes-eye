from __future__ import annotations

from datetime import UTC
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.whatsapp_lead import WhatsAppLead, WhatsAppLeadSource, WhatsAppLeadStatus

if TYPE_CHECKING:
    pass


class WhatsAppRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        lead_code: str,
        source_context: WhatsAppLeadSource,
        items_snapshot: dict,
        subtotal_mxn: int,
        generated_message: str,
        customer_name: str | None = None,
        customer_phone: str | None = None,
        postal_code: str | None = None,
        cart_id: int | None = None,
        order_id: int | None = None,
    ) -> WhatsAppLead:
        lead = WhatsAppLead(
            lead_code=lead_code,
            source_context=source_context,
            status=WhatsAppLeadStatus.NEW,
            customer_name=customer_name,
            customer_phone=customer_phone,
            postal_code=postal_code,
            items_snapshot=items_snapshot,
            subtotal_mxn=subtotal_mxn,
            cart_id=cart_id,
            order_id=order_id,
            generated_message=generated_message,
            admin_notes=None,
            created_at=self._now_iso(),
            updated_at=self._now_iso(),
        )
        self.db.add(lead)
        self.db.flush()
        return lead

    def get_by_id(self, lead_id: int) -> WhatsAppLead | None:
        stmt = (
            select(WhatsAppLead)
            .where(WhatsAppLead.id == lead_id)
            .options(selectinload(WhatsAppLead.cart), selectinload(WhatsAppLead.order))
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_lead_code(self, lead_code: str) -> WhatsAppLead | None:
        stmt = select(WhatsAppLead).where(WhatsAppLead.lead_code == lead_code)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_leads(
        self,
        page: int = 1,
        page_size: int = 20,
        status: WhatsAppLeadStatus | None = None,
        source_context: WhatsAppLeadSource | None = None,
    ) -> tuple[list[WhatsAppLead], int]:
        stmt = select(WhatsAppLead).order_by(WhatsAppLead.created_at.desc())
        count_stmt = select(WhatsAppLead.id)

        if status:
            stmt = stmt.where(WhatsAppLead.status == status)
            count_stmt = count_stmt.where(WhatsAppLead.status == status)
        if source_context:
            stmt = stmt.where(WhatsAppLead.source_context == source_context)
            count_stmt = count_stmt.where(WhatsAppLead.source_context == source_context)

        total = len(self.db.execute(count_stmt).scalars().all())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        leads = self.db.execute(stmt).scalars().all()
        return list(leads), total

    def update_status(
        self, lead_id: int, status: WhatsAppLeadStatus, admin_notes: str | None = None
    ) -> WhatsAppLead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        lead.status = status
        if admin_notes is not None:
            lead.admin_notes = admin_notes
        lead.updated_at = self._now_iso()
        self.db.flush()
        return lead

    def _now_iso(self) -> str:
        from datetime import datetime

        return datetime.now(UTC).isoformat().replace("+00:00", "Z")
