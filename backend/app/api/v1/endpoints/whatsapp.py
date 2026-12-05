
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user_optional
from app.db.session import get_db
from app.models import Cart, Order, ProductVariant, User
from app.schemas.whatsapp import (
    WhatsAppHandoffRequest,
    WhatsAppHandoffResponse,
)
from app.services import CartService, WhatsAppService

router = APIRouter()


def get_whatsapp_service(db: Annotated[Session, Depends(get_db)]) -> WhatsAppService:
    return WhatsAppService(db)


def get_cart_service(db: Annotated[Session, Depends(get_db)]) -> CartService:
    return CartService(db)


def get_session_token(
    x_cart_session: Annotated[str | None, Header(alias="X-Cart-Session")] = None,
) -> str | None:
    return x_cart_session


@router.post(
    "/handoff",
    response_model=WhatsAppHandoffResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear handoff a WhatsApp Business",
    description="Genera un enlace de WhatsApp con mensaje prellenado para consultar sobre productos, carrito o orden",
)
def create_whatsapp_handoff(
    handoff_data: WhatsAppHandoffRequest,
    whatsapp_service: Annotated[WhatsAppService, Depends(get_whatsapp_service)],
    cart_service: Annotated[CartService, Depends(get_cart_service)],
    session_token: Annotated[str | None, Depends(get_session_token)] = None,
    current_user: Annotated[User | None, Depends(get_current_user_optional)] = None,
) -> WhatsAppHandoffResponse:
    user_id = current_user.id if current_user else None

    # Handle different source contexts
    if handoff_data.source_context.value == "product_detail":
        if not handoff_data.variant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="variant_id es requerido para source_context=product_detail",
            )
        variant = whatsapp_service.db.get(ProductVariant, handoff_data.variant_id)
        if not variant or not variant.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Variante de producto no encontrada",
            )
        lead, message = whatsapp_service.create_handoff_from_product(
            variant_id=handoff_data.variant_id,
            quantity=handoff_data.quantity,
            customer_name=handoff_data.customer_name,
            customer_phone=handoff_data.customer_phone,
            postal_code=handoff_data.postal_code,
        )

    elif handoff_data.source_context.value == "cart":
        cart = None
        if handoff_data.cart_id:
            cart = whatsapp_service.db.get(Cart, handoff_data.cart_id)
        else:
            # Get current cart from session/user
            cart = cart_service.get_cart(session_token=session_token, user_id=user_id)
        if not cart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Carrito no encontrado",
            )
        if not cart.items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El carrito está vacío",
            )
        lead, message = whatsapp_service.create_handoff_from_cart(
            cart=cart,
            customer_name=handoff_data.customer_name,
            customer_phone=handoff_data.customer_phone,
            postal_code=handoff_data.postal_code,
        )

    elif handoff_data.source_context.value == "order_confirmation":
        if not handoff_data.order_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="order_id es requerido para source_context=order_confirmation",
            )
        order = whatsapp_service.db.get(Order, handoff_data.order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Orden no encontrada",
            )
        # Verify ownership if user is authenticated
        if user_id and order.user_id != user_id:
            # Allow if user has access token
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para acceder a esta orden",
            )
        lead, message = whatsapp_service.create_handoff_from_order(
            order=order,
            customer_name=handoff_data.customer_name,
            customer_phone=handoff_data.customer_phone,
            postal_code=handoff_data.postal_code,
        )

    elif handoff_data.source_context.value == "floating_concierge":
        lead, message = whatsapp_service.create_handoff_from_floating_concierge(
            customer_name=handoff_data.customer_name,
            customer_phone=handoff_data.customer_phone,
            postal_code=handoff_data.postal_code,
        )

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"source_context no válido: {handoff_data.source_context}",
        )

    whatsapp_url = whatsapp_service.build_whatsapp_url(message)
    items_count = len(lead.items_snapshot.get("items", []))

    return WhatsAppHandoffResponse(
        lead_code=lead.lead_code,
        whatsapp_url=whatsapp_url,
        message_preview=message[:500] + ("..." if len(message) > 500 else ""),
        items_count=items_count,
    )
