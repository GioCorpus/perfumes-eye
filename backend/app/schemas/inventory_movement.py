from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class InventoryMovementType(str):
    INBOUND = "inbound"
    OUTBOUND = "outbound"
    ADJUSTMENT_INCREASE = "adjustment_increase"
    ADJUSTMENT_DECREASE = "adjustment_decrease"
    SUPPLIER_STOCK_UPDATE = "supplier_stock_update"
    RETURN = "return"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    MADE_TO_ORDER_ALLOCATED = "made_to_order_allocated"
    MADE_TO_ORDER_RELEASED = "made_to_order_released"


class InventoryMovementBase(BaseModel):
    variant_id: int
    movement_type: Literal[
        "inbound",
        "outbound",
        "adjustment_increase",
        "adjustment_decrease",
        "supplier_stock_update",
        "return",
        "transfer_in",
        "transfer_out",
        "made_to_order_allocated",
        "made_to_order_released",
    ]
    quantity_delta: int = Field(..., description="Positive for inbound, negative for outbound")
    stock_before: int
    stock_after: int
    unit_cost_mxn: Optional[int] = Field(None, ge=0, description="Unit cost in MXN cents")
    batch_code: Optional[str] = Field(None, max_length=100)
    supplier_id: Optional[int] = None
    reference_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class InventoryMovementCreate(InventoryMovementBase):
    pass


class InventoryMovementRead(InventoryMovementBase):
    id: int
    actor_user_id: Optional[int] = None
    is_reconciled: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InventoryMovementList(BaseModel):
    items: list[InventoryMovementRead]
    total: int
    page: int
    page_size: int
    total_pages: int


class InventoryMovementFilterParams(BaseModel):
    variant_id: Optional[int] = None
    movement_type: Optional[str] = None
    supplier_id: Optional[int] = None
    actor_user_id: Optional[int] = None
    batch_code: Optional[str] = None
    date_from: Optional[str] = None  # ISO date string
    date_to: Optional[str] = None  # ISO date string
