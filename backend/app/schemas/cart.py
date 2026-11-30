from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.cart import CartStatus
from app.models.product import InventorySource


# --- Cart Item ---
class CartItemRead(BaseModel):
    id: int
    cart_id: int
    variant_id: int
    quantity: int
    unit_price_snapshot_mxn: int
    created_at: datetime
    updated_at: datetime

    # Variant details (denormalized for response)
    sku: str
    variant_name: str
    size_ml: Optional[int] = None
    is_tester: bool
    product_name: str
    product_slug: str
    brand_name: str
    brand_slug: str
    primary_image_url: Optional[str] = None
    inventory_source: InventorySource
    lead_time_days: Optional[int] = None
    is_active: bool  # variant is_active
    product_is_active: bool  # product is_active
    current_price_mxn: int  # current price from variant
    available_stock: int  # available quantity from inventory

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class CartItemCreate(BaseModel):
    variant_id: int = Field(..., gt=0)
    quantity: int = Field(default=1, gt=0, le=999)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., gt=0, le=999)


# --- Cart ---
class CartRead(BaseModel):
    id: int
    session_token: str
    user_id: Optional[int] = None
    status: CartStatus
    expires_at: datetime
    created_at: datetime
    updated_at: datetime
    items: list[CartItemRead] = []

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class CartCreate(BaseModel):
    # session_token is generated server-side
    pass


# --- Validation ---
class CartValidationWarning(BaseModel):
    type: Literal[
        "STOCK_LIMITED", "PRICE_CHANGED", "VARIANT_INACTIVE", "PRODUCT_INACTIVE", "BACKORDER"
    ]
    variant_id: int
    sku: str
    message: str
    current_value: Optional[int] = None
    requested_value: Optional[int] = None


class CartValidationSummary(BaseModel):
    immediate_items_count: int = 0
    backorder_items_count: int = 0
    subtotal_mxn: int = 0
    warnings: list[CartValidationWarning] = []
    is_valid: bool = True


# --- Merge ---
class CartMergeRequest(BaseModel):
    guest_session_token: str = Field(..., min_length=1, max_length=64)
