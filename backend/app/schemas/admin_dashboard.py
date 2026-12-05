from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

if TYPE_CHECKING:
    pass


class DashboardRevenueByOrigin(BaseModel):
    origin_type: str
    revenue_mxn: Decimal
    order_count: int
    avg_order_value_mxn: Decimal


class DashboardRevenueByInventorySource(BaseModel):
    inventory_source: str
    revenue_mxn: Decimal
    order_count: int


class DashboardWhatsAppMetrics(BaseModel):
    total_leads: int
    converted_leads: int
    conversion_rate: float
    by_source: dict[str, int]
    by_status: dict[str, int]


class DashboardLowStockAlert(BaseModel):
    variant_id: int
    sku: str
    product_name: str
    stock_on_hand: int
    low_stock_threshold: int
    inventory_source: str


class DashboardOrdersAwaitingFulfillment(BaseModel):
    order_id: int
    order_number: str
    customer_name: str
    total_mxn: Decimal
    status: str
    created_at: datetime


class DashboardSummary(BaseModel):
    # Revenue metrics
    total_revenue_mxn: Decimal
    paid_order_count: int
    avg_order_value_mxn: Decimal

    # Breakdowns
    revenue_by_origin: list[DashboardRevenueByOrigin]
    revenue_by_inventory_source: list[DashboardRevenueByInventorySource]

    # WhatsApp conversion
    whatsapp_metrics: DashboardWhatsAppMetrics

    # Alerts
    low_stock_alerts: list[DashboardLowStockAlert]
    orders_awaiting_fulfillment: list[DashboardOrdersAwaitingFulfillment]

    # Timestamps
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)
