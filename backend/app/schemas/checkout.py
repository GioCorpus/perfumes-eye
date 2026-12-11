from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus, PaymentProvider, PaymentStatus
from app.models.product import InventorySource
from app.schemas.cart import CartValidationSummary


# --- Shipping Quote ---
class ShippingQuoteRequest(BaseModel):
    postal_code: str = Field(
        ..., pattern=r"^\d{5}$", description="Código postal mexicano de 5 dígitos"
    )
    items: list["ShippingQuoteItem"] = Field(..., min_length=1)


class ShippingQuoteItem(BaseModel):
    variant_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0, le=999)
    inventory_source: InventorySource
    lead_time_days: int | None = None


class ShippingOption(BaseModel):
    method: Literal["standard", "express", "ground_only"]
    carrier: str
    cost_mxn: int
    estimated_days: int
    description: str


class ShippingQuoteResponse(BaseModel):
    postal_code: str
    options: list[ShippingOption]
    free_shipping_threshold_mxn: int
    free_shipping_eligible: bool


# --- Checkout / Order Creation ---
class CheckoutAddress(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    phone: str | None = Field(None, max_length=30)
    email: str = Field(..., max_length=255)
    address_line1: str = Field(..., min_length=1, max_length=200)
    address_line2: str | None = Field(None, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    postal_code: str = Field(..., pattern=r"^\d{5}$")
    country: str = Field(default="MX", max_length=2)


class CheckoutItem(BaseModel):
    variant_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0, le=999)
    unit_price_mxn: int
    inventory_source: InventorySource
    lead_time_days: int | None = None


class CheckoutRequest(BaseModel):
    shipping_address: CheckoutAddress
    shipping_method: Literal["standard", "express", "ground_only"]
    payment_provider: PaymentProvider
    customer_notes: str | None = None
    items: list[CheckoutItem] = Field(..., min_length=1)


class OrderItemRead(BaseModel):
    id: int
    order_id: int
    variant_id: int
    quantity: int
    unit_price_mxn: int
    line_total_mxn: int
    inventory_source: InventorySource
    lead_time_days: int | None = None
    supplier_id: int | None = None
    unit_cost_mxn: int | None = None
    batch_code: str | None = None
    created_at: datetime
    updated_at: datetime

    # Denormalized variant details
    sku: str
    variant_name: str
    size_ml: int | None = None
    is_tester: bool
    product_name: str
    product_slug: str
    brand_name: str
    brand_slug: str
    primary_image_url: str | None = None

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class PaymentRead(BaseModel):
    id: int
    order_id: int
    provider: PaymentProvider
    external_payment_id: str | None = None
    external_checkout_url: str | None = None
    external_checkout_expires_at: datetime | None = None
    amount_mxn: int
    currency: str
    status: PaymentStatus
    payment_method: str | None = None
    failure_reason: str | None = None
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class OrderRead(BaseModel):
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
    notes: str | None = None
    customer_notes: str | None = None
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None = None
    cancelled_at: datetime | None = None
    items: list[OrderItemRead] = []
    payment: PaymentRead | None = None

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class OrderCreateResponse(BaseModel):
    order: OrderRead
    cart_validation: CartValidationSummary
    payment_checkout_url: str | None = None
    payment_expires_at: datetime | None = None


# --- Order Lookup ---
class OrderLookupResponse(BaseModel):
    order: OrderRead


class CheckoutResponse(BaseModel):
    order: OrderRead
    payment_checkout_url: str | None = None
    payment_expires_at: datetime | None = None
