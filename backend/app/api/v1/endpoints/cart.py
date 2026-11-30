from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user, get_current_user_optional
from app.db.session import get_db
from app.models.user import User
from app.schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartMergeRequest,
    CartRead,
    CartValidationSummary,
)
from app.services import CartService, CartValidationError

router = APIRouter()


def get_cart_service(db: Session = Depends(get_db)) -> CartService:
    return CartService(db)


def get_session_token(
    x_cart_session: Optional[str] = Header(None, alias="X-Cart-Session"),
) -> Optional[str]:
    return x_cart_session


@router.get("", response_model=CartRead, summary="Obtener carrito actual")
def get_cart(
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    session_token: Optional[str] = Depends(get_session_token),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    cart = cart_service.get_cart(session_token=session_token, user_id=user_id)

    if session_token is None and cart:
        response.headers["X-Cart-Session"] = cart.session_token

    return cart


@router.post(
    "/items",
    response_model=CartRead,
    status_code=status.HTTP_201_CREATED,
    summary="Agregar item al carrito",
)
def add_cart_item(
    item_data: CartItemCreate,
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    session_token: Optional[str] = Depends(get_session_token),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    try:
        cart = cart_service.add_item(item_data, session_token=session_token, user_id=user_id)
        if session_token is None:
            response.headers["X-Cart-Session"] = cart.session_token
        return cart
    except CartValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": e.message, "variant_id": e.variant_id, "sku": e.sku},
        )


@router.patch("/items/{item_id}", response_model=CartRead, summary="Actualizar cantidad de item")
def update_cart_item(
    item_id: int,
    item_data: CartItemUpdate,
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    session_token: Optional[str] = Depends(get_session_token),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    try:
        cart = cart_service.update_item(
            item_id, item_data.quantity, session_token=session_token, user_id=user_id
        )
        if session_token is None:
            response.headers["X-Cart-Session"] = cart.session_token
        return cart
    except CartValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": e.message, "variant_id": e.variant_id, "sku": e.sku},
        )


@router.delete("/items/{item_id}", response_model=CartRead, summary="Eliminar item del carrito")
def remove_cart_item(
    item_id: int,
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    session_token: Optional[str] = Depends(get_session_token),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    try:
        cart = cart_service.remove_item(item_id, session_token=session_token, user_id=user_id)
        if session_token is None:
            response.headers["X-Cart-Session"] = cart.session_token
        return cart
    except CartValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": e.message, "variant_id": e.variant_id, "sku": e.sku},
        )


@router.post(
    "/validate", response_model=CartValidationSummary, summary="Validar carrito para checkout"
)
def validate_cart(
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    session_token: Optional[str] = Depends(get_session_token),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    summary = cart_service.validate_cart(session_token=session_token, user_id=user_id)
    if session_token is None:
        cart = cart_service.get_cart(session_token=session_token, user_id=user_id)
        if cart:
            response.headers["X-Cart-Session"] = cart.session_token
    return summary


@router.post("/merge", response_model=CartRead, summary="Fusionar carrito invitado con usuario")
def merge_cart(
    merge_data: CartMergeRequest,
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    current_user: User = Depends(get_current_user),
):
    cart = cart_service.merge_guest_cart(merge_data.guest_session_token, current_user.id)
    response.headers["X-Cart-Session"] = cart.session_token
    return cart


@router.delete("", response_model=CartRead, summary="Vaciar carrito")
def clear_cart(
    response: Response,
    cart_service: CartService = Depends(get_cart_service),
    session_token: Optional[str] = Depends(get_session_token),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    cart = cart_service.clear_cart(session_token=session_token, user_id=user_id)
    if session_token is None and cart:
        response.headers["X-Cart-Session"] = cart.session_token
    return cart
