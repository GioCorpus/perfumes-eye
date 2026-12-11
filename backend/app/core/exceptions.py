from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings

if TYPE_CHECKING:
    pass


def _error_response(
    request: Request,
    status_code: int,
    message: str,
    error_code: str,
    details: dict | None = None,
) -> JSONResponse:
    """Build a standardized error response with request_id."""
    request_id = getattr(request.state, "request_id", str(uuid.uuid4())[:8])
    content = {
        "error": {
            "code": error_code,
            "message": message,
            "request_id": request_id,
        }
    }
    if details and settings.APP_DEBUG:
        content["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=content)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors (422)."""
    details = None
    if settings.APP_DEBUG:
        details = {"errors": exc.errors()}
    return _error_response(
        request,
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        "Datos de entrada inválidos",
        "VALIDATION_ERROR",
        details,
    )


async def pydantic_validation_exception_handler(
    request: Request, exc: ValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors from model validation."""
    details = None
    if settings.APP_DEBUG:
        details = {"errors": exc.errors()}
    return _error_response(
        request,
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        "Error de validación",
        "VALIDATION_ERROR",
        details,
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Handle FastAPI/Starlette HTTP exceptions."""
    return _error_response(
        request,
        exc.status_code,
        exc.detail,
        f"HTTP_{exc.status_code}",
    )


async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    """Handle database integrity errors (duplicate keys, FK violations)."""
    detail = "Conflicto de datos: registro duplicado o referencia inválida"
    error_code = "INTEGRITY_ERROR"

    # Try to extract constraint name for more specific message
    error_str = str(exc.orig) if exc.orig else str(exc)
    if "duplicate key" in error_str.lower() or "unique constraint" in error_str.lower():
        detail = "Ya existe un registro con estos datos"
        error_code = "DUPLICATE_ENTRY"
    elif "foreign key" in error_str.lower():
        detail = "Referencia a un registro que no existe"
        error_code = "FOREIGN_KEY_VIOLATION"

    return _error_response(
        request,
        status.HTTP_409_CONFLICT,
        detail,
        error_code,
        {"db_error": error_str} if settings.APP_DEBUG else None,
    )


async def operational_error_handler(request: Request, exc: OperationalError) -> JSONResponse:
    """Handle database operational errors (connection, timeout)."""
    return _error_response(
        request,
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "Servicio temporalmente no disponible",
        "DATABASE_UNAVAILABLE",
        {"db_error": str(exc)} if settings.APP_DEBUG else None,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for unhandled exceptions - never leak internals in production."""
    # Log the full exception server-side (logging handled by middleware)
    return _error_response(
        request,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Error interno del servidor" if not settings.APP_DEBUG else str(exc),
        "INTERNAL_ERROR",
        {"exception": type(exc).__name__, "detail": str(exc)} if settings.APP_DEBUG else None,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers with the FastAPI app."""
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ValidationError, pydantic_validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(OperationalError, operational_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
