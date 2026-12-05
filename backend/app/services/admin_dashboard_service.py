from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy.orm import Session

from app.repositories.admin_dashboard_repository import AdminDashboardRepository
from app.schemas.admin_dashboard import (
    DashboardLowStockAlert,
    DashboardOrdersAwaitingFulfillment,
    DashboardRevenueByInventorySource,
    DashboardRevenueByOrigin,
    DashboardSummary,
    DashboardWhatsAppMetrics,
)

if TYPE_CHECKING:
    pass


class AdminDashboardService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AdminDashboardRepository(db)

    def get_summary(self) -> DashboardSummary:
        total_revenue, paid_order_count, avg_order_value = self.repo.get_revenue_metrics()
        revenue_by_origin = self.repo.get_revenue_by_origin()
        revenue_by_inventory = self.repo.get_revenue_by_inventory_source()
        whatsapp_metrics = self.repo.get_whatsapp_metrics()
        low_stock_alerts = self.repo.get_low_stock_alerts()
        orders_awaiting = self.repo.get_orders_awaiting_fulfillment()

        return DashboardSummary(
            total_revenue_mxn=total_revenue,
            paid_order_count=paid_order_count,
            avg_order_value_mxn=avg_order_value,
            revenue_by_origin=[
                DashboardRevenueByOrigin(
                    origin_type=r["origin_type"],
                    revenue_mxn=r["revenue_mxn"],
                    order_count=r["order_count"],
                    avg_order_value_mxn=r["avg_order_value_mxn"],
                )
                for r in revenue_by_origin
            ],
            revenue_by_inventory_source=[
                DashboardRevenueByInventorySource(
                    inventory_source=r["inventory_source"],
                    revenue_mxn=r["revenue_mxn"],
                    order_count=r["order_count"],
                )
                for r in revenue_by_inventory
            ],
            whatsapp_metrics=DashboardWhatsAppMetrics(
                total_leads=whatsapp_metrics["total_leads"],
                converted_leads=whatsapp_metrics["converted_leads"],
                conversion_rate=whatsapp_metrics["conversion_rate"],
                by_source=whatsapp_metrics["by_source"],
                by_status=whatsapp_metrics["by_status"],
            ),
            low_stock_alerts=[
                DashboardLowStockAlert(
                    variant_id=r["variant_id"],
                    sku=r["sku"],
                    product_name=r["product_name"],
                    stock_on_hand=r["stock_on_hand"],
                    low_stock_threshold=r["low_stock_threshold"],
                    inventory_source=r["inventory_source"],
                )
                for r in low_stock_alerts
            ],
            orders_awaiting_fulfillment=[
                DashboardOrdersAwaitingFulfillment(
                    order_id=r["order_id"],
                    order_number=r["order_number"],
                    customer_name=r["customer_name"],
                    total_mxn=r["total_mxn"],
                    status=r["status"],
                    created_at=r["created_at"],
                )
                for r in orders_awaiting
            ],
            generated_at=datetime.now(UTC),
        )
