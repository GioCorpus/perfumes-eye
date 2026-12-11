from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus, PaymentStatus
from app.models.shipment import ShipmentStatus

if TYPE_CHECKING:
    pass


class AdminOrderItemRead(BaseModel):
    id: int
    variant_id: int
    sku: str
    product_name: str
    variant_name: str
    quantity: int
    unit_price_mxn: int
    line_total_mxn: int
    inventory_source: str
    lead_time_days: int | None = None
    unit_cost_mxn: int | None = None
    batch_code: str | None = None

    model_config = ConfigDict(from_attributes=True)


class AdminOrderPaymentRead(BaseModel):
    id: int
    provider: str
    external_payment_id: str | None = None
    amount_mxn: int
    currency: str
    status: PaymentStatus
    payment_method: str | None = None
    failure_reason: str | None = None
    confirmed_at: str | None = None
    created_at: str

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class AdminShipmentRead(BaseModel):
    id: int
    carrier_name: str
    tracking_number: str
    tracking_url: str | None = None
    service_type: str | None = None
    status: ShipmentStatus
    shipped_at: str | None = None
    delivered_at: str | None = None
    notes: str | None = None
    created_at: str
    updated_at: str

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class AdminOrderStatusHistoryRead(BaseModel):
    id: int
    from_status: str | None = None
    to_status: str
    actor_user_id: int | None = None
    actor_name: str | None = None
    notes: str | None = None
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class AdminOrderRead(BaseModel):
    id: int
    order_number: str
    access_token: str
    user_id: int | None = None
    status: OrderStatus
    customer_email: str
    customer_phone: str | None = None
    customer_name: str
    shipping_address_line1: str
    shipping_address_line2: str | None = None
    shipping_city: str
    shipping_state: str
    shipping_postal_code: str
    shipping_country: str
    shipping_method: str | None = None
    shipping_carrier: str | None = None
    shipping_cost_mxn: int
    shipping_lead_time_days: int | None = None
    subtotal_mxn: int
    shipping_mxn: int
    tax_mxn: int
    discount_mxn: int
    total_mxn: int
    payment_id: int | None = None
    notes: str | None = None
    customer_notes: str | None = None
    created_at: str
    updated_at: str
    confirmed_at: str | None = None
    cancelled_at: str | None = None
    items: list[AdminOrderItemRead] = []
    payment: AdminOrderPaymentRead | None = None
    shipments: list[AdminShipmentRead] = []
    status_history: list[AdminOrderStatusHistoryRead] = []

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class AdminOrderList(BaseModel):
    items: list[AdminOrderRead]
    total: int
    page: int
    page_size: int


class AdminOrderFilterParams(BaseModel):
    status: OrderStatus | None = None
    payment_status: PaymentStatus | None = None
    origin_type: str | None = None  # ARABIAN, DESIGNER
    q: str | None = Field(
        None, max_length=100, description="Search in order_number, customer_name, customer_phone"
    )
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)


class AdminOrderStatusUpdate(BaseModel):
    status: OrderStatus
    notes: str | None = None


class AdminShipmentCreate(BaseModel):
    carrier_name: str = Field(..., max_length=100)
    tracking_number: str = Field(..., max_length=100)
    tracking_url: str | None = Field(None, max_length=500)
    service_type: str | None = Field(None, max_length=50)
    notes: str | None = None


class AdminShipmentUpdate(BaseModel):
    status: ShipmentStatus
    tracking_url: str | None = Field(None, max_length=500)
    shipped_at: str | None = None
    delivered_at: str | None = None
    notes: str | None = None


class AdminWhatsAppLeadConvert(BaseModel):
    order_id: int
    notes: str | None = None
