from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_or_staff
from app.db.session import get_db
from app.models import User
from app.repositories.whatsapp_repository import WhatsAppRepository
from app.schemas.whatsapp import (
    WhatsAppLeadFilterParams,
    WhatsAppLeadList,
    WhatsAppLeadRead,
    WhatsAppLeadStatusUpdate,
)

router = APIRouter(prefix="/whatsapp", tags=["Admin - WhatsApp Leads"])


def get_whatsapp_repo(db: Annotated[Session, Depends(get_db)]) -> WhatsAppRepository:
    return WhatsAppRepository(db)


@router.get(
    "/leads",
    response_model=WhatsAppLeadList,
    summary="Listar leads de WhatsApp (admin/staff)",
    description="Obtiene una lista paginada y filtrada de leads de WhatsApp",
)
def list_whatsapp_leads(
    filter_params: Annotated[WhatsAppLeadFilterParams, Depends()],
    whatsapp_repo: Annotated[WhatsAppRepository, Depends(get_whatsapp_repo)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> WhatsAppLeadList:
    leads, total = whatsapp_repo.list_leads(
        page=filter_params.page,
        page_size=filter_params.page_size,
        status=filter_params.status,
        source_context=filter_params.source_context,
    )
    return WhatsAppLeadList(
        items=leads,
        total=total,
        page=filter_params.page,
        page_size=filter_params.page_size,
    )


@router.get(
    "/leads/{lead_id}",
    response_model=WhatsAppLeadRead,
    summary="Obtener lead de WhatsApp por ID (admin/staff)",
    description="Obtiene los detalles de un lead de WhatsApp específico",
)
def get_whatsapp_lead(
    lead_id: int,
    whatsapp_repo: Annotated[WhatsAppRepository, Depends(get_whatsapp_repo)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> WhatsAppLeadRead:
    lead = whatsapp_repo.get_by_id(lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead de WhatsApp no encontrado",
        )
    return lead


@router.patch(
    "/leads/{lead_id}",
    response_model=WhatsAppLeadRead,
    summary="Actualizar estado de lead de WhatsApp (admin/staff)",
    description="Actualiza el estado y notas administrativas de un lead de WhatsApp",
)
def update_whatsapp_lead(
    lead_id: int,
    update_data: WhatsAppLeadStatusUpdate,
    whatsapp_repo: Annotated[WhatsAppRepository, Depends(get_whatsapp_repo)],
    current_user: Annotated[User, Depends(require_admin_or_staff)],
) -> WhatsAppLeadRead:
    lead = whatsapp_repo.update_status(
        lead_id=lead_id,
        status=update_data.status,
        admin_notes=update_data.admin_notes,
    )
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead de WhatsApp no encontrado",
        )
    return lead
