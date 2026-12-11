from __future__ import annotations

import json
import logging
import sys
import time
import uuid
from contextvars import ContextVar
from typing import TYPE_CHECKING

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import settings

if TYPE_CHECKING:
    pass

# Context variable to store request_id across async calls
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# Sensitive fields to redact from logs
SENSITIVE_FIELDS = frozenset(
    {
        "password",
        "token",
        "authorization",
        "x-webhook-signature",
        "secret",
        "api_key",
        "access_token",
        "refresh_token",
        "hashed_password",
        "card_number",
        "cvv",
        "pin",
        "ssn",
        "credit_card",
        "unit_cost_mxn",
        "acquisition_cost",
        "supplier_cost",
    }
)

# Fields to never log at all
BLOCKED_FIELDS = frozenset({"password", "hashed_password", "secret", "api_key"})


def redact_dict(data: dict, prefix: str = "") -> dict:
    """Recursively redact sensitive fields from a dictionary."""
    result = {}
    for key, value in data.items():
        full_key = f"{prefix}.{key}" if prefix else key
        key_lower = key.lower()

        if key_lower in BLOCKED_FIELDS:
            result[key] = "[REDACTED]"
        elif any(sensitive in key_lower for sensitive in SENSITIVE_FIELDS):
            result[key] = "[REDACTED]"
        elif isinstance(value, dict):
            result[key] = redact_dict(value, full_key)
        elif isinstance(value, list):
            result[key] = [
                redact_dict(item, f"{full_key}[{i}]") if isinstance(item, dict) else item
                for i, item in enumerate(value)
            ]
        else:
            result[key] = value
    return result


class StructuredJSONFormatter(logging.Formatter):
    """JSON formatter with sensitive field redaction."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": request_id_var.get(),
        }

        extra_fields = {}
        for key, value in record.__dict__.items():
            if key not in {
                "name",
                "msg",
                "args",
                "created",
                "filename",
                "funcName",
                "levelname",
                "levelno",
                "lineno",
                "module",
                "msecs",
                "message",
                "pathname",
                "process",
                "processName",
                "relativeCreated",
                "thread",
                "threadName",
                "exc_info",
                "exc_text",
                "stack_info",
                "asctime",
            }:
                extra_fields[key] = value

        if extra_fields:
            log_data["extra"] = redact_dict(extra_fields)

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, ensure_ascii=False)


def setup_logging() -> None:
    """Configure application-wide structured JSON logging."""
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredJSONFormatter(datefmt="%Y-%m-%dT%H:%M:%S%z"))

    log_level = logging.DEBUG if settings.APP_DEBUG else logging.INFO
    root_logger.setLevel(log_level)
    root_logger.addHandler(handler)

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if settings.APP_DEBUG else logging.WARNING
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log requests with request_id and timing."""

    def __init__(self, app):
        super().__init__(app)
        self.logger = get_logger("request")

    async def dispatch(self, request: Request, call_next) -> Response:
        # Generate or extract request_id
        request_id = request.headers.get("x-request-id", str(uuid.uuid4())[:8])

        # Set request_id in context
        token = request_id_var.set(request_id)
        request.state.request_id = request_id

        start_time = time.perf_counter()

        try:
            response = await call_next(request)
            return response
        except Exception:
            duration_ms = (time.perf_counter() - start_time) * 1000
            self.logger.error(
                "HTTP request failed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "query_string": str(request.url.query),
                    "status_code": 500,
                    "duration_ms": round(duration_ms, 2),
                },
            )
            raise
        finally:
            duration_ms = (time.perf_counter() - start_time) * 1000
            status_code = getattr(response, "status_code", 500) if "response" in locals() else 500
            self.logger.info(
                "HTTP request completed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "query_string": str(request.url.query),
                    "status_code": status_code,
                    "duration_ms": round(duration_ms, 2),
                },
            )
            request_id_var.reset(token)
