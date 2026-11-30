from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class InventoryRead(BaseModel):
    id: int
    variant_id: int
    stock_on_hand: int
    reserved_quantity: int
    available_quantity: int
    reorder_point: int
    reorder_quantity: int
    supplier_sku: Optional[str] = None
    supplier_lead_time_days: Optional[int] = None
    warehouse_location: Optional[str] = None
    is_tracked: bool
    allow_backorder: bool
    created_at: datetime
    updated_at: datetime
    last_counted_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
