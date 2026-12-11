from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.models import User
from app.models.whatsapp_lead import WhatsAppLead, WhatsAppLeadStatus
from app.schemas.admin_orders import (
    AdminOrderFilterParams,
    AdminOrderList,
    AdminOrderRead,
    AdminOrderStatusUpdate,
    AdminShipmentCreate,
    AdminShipmentRead,
    AdminShipmentUpdate,
    AdminWhatsAppLeadConvert,
)
from app.services.admin_fulfillment_service import AdminFulfillmentService

router = APIRouter(prefix="/orders", tags=["Admin - Orders"])


def get_fulfillment_service(db: Annotated[Session, Depends(get_db)]) -> AdminFulfillmentService:
    return AdminFulfillmentService(db)


@router.get(
    "",
    response_model=AdminOrderList,
    summary="List orders with filters and pagination (admin/staff)",
    description="Filter by status, payment_status, origin_type, and search query q",
)
def list_orders(
    filter_params: Annotated[AdminOrderFilterParams, Depends()],
    fulfillment_service: Annotated[AdminFulfillmentService, Depends(get_fulfillment_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> AdminOrderList:
    orders, total = fulfillment_service.list_orders(
        page=filter_params.page,
        page_size=filter_params.page_size,
        status=filter_params.status,
        payment_status=filter_params.payment_status,
        origin_type=filter_params.origin_type,
        q=filter_params.q,
    )
    return AdminOrderList(
        items=orders,
        total=total,
        page=filter_params.page,
        page_size=filter_params.page_size,
    )


@router.get(
    "/{order_id}",
    response_model=AdminOrderRead,
    summary="Get order detail with items, payment, shipments, and status history (admin/staff)",
)
def get_order_detail(
    order_id: int,
    fulfillment_service: Annotated[AdminFulfillmentService, Depends(get_fulfillment_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> AdminOrderRead:
    order = fulfillment_service.get_order_detail(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.patch(
    "/{order_id}/status",
    response_model=AdminOrderRead,
    summary="Update order status with validated transitions (admin/staff)",
    description="Valid transitions: PENDING_PAYMENT -> PAID | CANCELLED, PAID -> PREPARING | CANCELLED | REFUNDED, PREPARING -> FULFILLED | CANCELLED, FULFILLED -> REFUNDED",
)
def update_order_status(
    order_id: int,
    update_data: AdminOrderStatusUpdate,
    fulfillment_service: Annotated[AdminFulfillmentService, Depends(get_fulfillment_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> AdminOrderRead:
    try:
        order = fulfillment_service.update_order_status(
            order_id=order_id,
            new_status=update_data.status,
            actor_user_id=current_user.id,
            notes=update_data.notes,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.post(
    "/{order_id}/shipments",
    response_model=AdminShipmentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create shipment for order (admin/staff)",
    description="Creates shipment and transitions order to FULFILLED",
)
def create_shipment(
    order_id: int,
    shipment_data: AdminShipmentCreate,
    fulfillment_service: Annotated[AdminFulfillmentService, Depends(get_fulfillment_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> AdminShipmentRead:
    try:
        shipment = fulfillment_service.create_shipment(
            order_id=order_id,
            carrier_name=shipment_data.carrier_name,
            tracking_number=shipment_data.tracking_number,
            tracking_url=shipment_data.tracking_url,
            service_type=shipment_data.service_type,
            notes=shipment_data.notes,
            actor_user_id=current_user.id,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if not shipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return shipment


@router.patch(
    "/shipments/{shipment_id}",
    response_model=AdminShipmentRead,
    summary="Update shipment status and tracking (admin/staff)",
)
def update_shipment(
    shipment_id: int,
    update_data: AdminShipmentUpdate,
    fulfillment_service: Annotated[AdminFulfillmentService, Depends(get_fulfillment_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> AdminShipmentRead:
    shipment = fulfillment_service.update_shipment(
        shipment_id=shipment_id,
        status=update_data.status,
        tracking_url=update_data.tracking_url,
        shipped_at=update_data.shipped_at,
        delivered_at=update_data.delivered_at,
        notes=update_data.notes,
    )
    if not shipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found")
    return shipment


@router.post(
    "/whatsapp/leads/{lead_id}/convert-order",
    response_model=AdminOrderRead,
    summary="Convert WhatsApp lead to tracked order (admin/staff)",
    description="Links a closed WhatsApp lead to an existing order",
)
def convert_whatsapp_lead(
    lead_id: int,
    convert_data: AdminWhatsAppLeadConvert,
    fulfillment_service: Annotated[AdminFulfillmentService, Depends(get_fulfillment_service)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> AdminOrderRead:
    lead = fulfillment_service.db.get(WhatsAppLead, lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="WhatsApp lead not found")

    if lead.status == WhatsAppLeadStatus.CONVERTED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Lead already converted")

    try:
        order = fulfillment_service.convert_whatsapp_lead_to_order(
            lead_id=lead_id,
            order_id=convert_data.order_id,
            actor_user_id=current_user.id,
            notes=convert_data.notes,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order
