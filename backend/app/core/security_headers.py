from __future__ import annotations

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"

        # Referrer policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Permissions policy - restrict browser features
        response.headers["Permissions-Policy"] = (
            "accelerometer=(), camera=(), geolocation=(), gyroscope=(), "
            "magnetometer=(), microphone=(), payment=(), usb=()"
        )

        # HSTS - only enable in production behind HTTPS
        if settings.SECURITY_HSTS_ENABLED and not settings.APP_DEBUG:
            response.headers["Strict-Transport-Security"] = (
                f"max-age={settings.SECURITY_HSTS_MAX_AGE}; includeSubDomains; preload"
            )

        # Remove server header information - use setdefault to avoid issues with test client
        if "Server" in response.headers:
            try:
                del response.headers["Server"]
            except (AttributeError, KeyError):
                pass

        return response
