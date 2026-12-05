from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.models import User
from app.schemas.admin_dashboard import DashboardSummary
from app.services.admin_dashboard_service import AdminDashboardService

router = APIRouter(prefix="/dashboard", tags=["Admin - Dashboard"])


def get_dashboard_service(db: Annotated[Session, Depends(get_db)]) -> AdminDashboardService:
    return AdminDashboardService(db)


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Executive dashboard summary (admin/staff)",
    description="Returns MXN revenue, paid order count, AOV, breakdowns by origin/inventory, WhatsApp conversion metrics, low-stock alerts, and orders awaiting fulfillment",
)
def get_dashboard_summary(
    dashboard_service: Annotated[AdminDashboardService, Depends(get_dashboard_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> DashboardSummary:
    return dashboard_service.get_summary()
