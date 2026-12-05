from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.whatsapp_lead import WhatsAppLeadSource, WhatsAppLeadStatus


# --- Public WhatsApp Handoff ---
class WhatsAppHandoffRequest(BaseModel):
    source_context: WhatsAppLeadSource
    variant_id: int | None = Field(
        None, gt=0, description="ID de la variante (para product_detail)"
    )
    quantity: int = Field(1, gt=0, le=999, description="Cantidad (para product_detail)")
    cart_id: int | None = Field(None, description="ID del carrito (para cart handoff)")
    order_id: int | None = Field(None, description="ID de la orden (para order_confirmation)")
    customer_name: str | None = Field(None, max_length=200)
    customer_phone: str | None = Field(None, max_length=30)
    postal_code: str | None = Field(
        None, pattern=r"^\d{5}$", description="Código postal mexicano de 5 dígitos"
    )


class WhatsAppHandoffResponse(BaseModel):
    lead_code: str
    whatsapp_url: str
    message_preview: str
    items_count: int


# --- Admin WhatsApp Lead Schemas ---
class WhatsAppLeadItem(BaseModel):
    variant_id: int
    sku: str
    name: str
    size_ml: int | None = None
    is_tester: bool
    product_name: str
    product_slug: str
    brand_name: str
    quantity: int
    unit_price_mxn: int
    line_total_mxn: int
    inventory_source: str
    lead_time_days: int | None = None


class WhatsAppLeadRead(BaseModel):
    id: int
    lead_code: str
    source_context: WhatsAppLeadSource
    status: WhatsAppLeadStatus
    customer_name: str | None = None
    customer_phone: str | None = None
    postal_code: str | None = None
    items_snapshot: dict
    subtotal_mxn: int
    cart_id: int | None = None
    order_id: int | None = None
    generated_message: str
    admin_notes: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class WhatsAppLeadList(BaseModel):
    items: list[WhatsAppLeadRead]
    total: int
    page: int
    page_size: int


class WhatsAppLeadFilterParams(BaseModel):
    status: WhatsAppLeadStatus | None = None
    source_context: WhatsAppLeadSource | None = None
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)


class WhatsAppLeadStatusUpdate(BaseModel):
    status: WhatsAppLeadStatus
    admin_notes: str | None = None
