from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InventoryRead(BaseModel):
    id: int
    variant_id: int
    stock_on_hand: int
    reserved_quantity: int
    available_quantity: int
    reorder_point: int
    reorder_quantity: int
    supplier_sku: str | None = None
    supplier_lead_time_days: int | None = None
    warehouse_location: str | None = None
    is_tracked: bool
    allow_backorder: bool
    created_at: datetime
    updated_at: datetime
    last_counted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
