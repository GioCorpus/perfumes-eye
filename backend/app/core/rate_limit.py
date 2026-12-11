from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings

if TYPE_CHECKING:
    pass


@dataclass
class RateLimitBucket:
    """Token bucket for rate limiting."""

    tokens: float
    last_refill: float = field(default_factory=time.monotonic)
    capacity: int = 10
    refill_rate: float = 10.0

    def consume(self, tokens: int = 1) -> tuple[bool, float]:
        now = time.monotonic()
        elapsed_minutes = (now - self.last_refill) / 60.0
        self.tokens = min(self.capacity, self.tokens + elapsed_minutes * self.refill_rate)
        self.last_refill = now

        if self.tokens >= tokens:
            self.tokens -= tokens
            return True, 0.0

        needed = tokens - self.tokens
        retry_after = (needed / self.refill_rate) * 60.0
        return False, retry_after


class InMemoryRateLimiter:
    """In-memory rate limiter with per-key buckets."""

    def __init__(self):
        self.buckets: dict[str, RateLimitBucket] = defaultdict(lambda: RateLimitBucket(tokens=10.0))
        self._cleanup_threshold = 10000

    def _get_key(self, identifier: str, endpoint: str) -> str:
        return f"{identifier}:{endpoint}"

    def check_limit(
        self,
        identifier: str,
        endpoint: str,
        limit: int,
        window_minutes: int = 1,
    ) -> tuple[bool, dict]:
        if not settings.RATE_LIMIT_ENABLED:
            return True, {}

        key = self._get_key(identifier, endpoint)
        bucket = self.buckets[key]

        if bucket.capacity != limit or bucket.refill_rate != limit / window_minutes:
            bucket.capacity = limit
            bucket.refill_rate = limit / window_minutes

        allowed, retry_after = bucket.consume(1)

        headers = {
            "X-RateLimit-Limit": str(limit),
            "X-RateLimit-Remaining": str(max(0, int(bucket.tokens))),
            "X-RateLimit-Reset": str(int(time.time() + retry_after)),
        }

        if not allowed:
            headers["Retry-After"] = str(int(retry_after) + 1)

        if len(self.buckets) > self._cleanup_threshold:
            self._cleanup()

        return allowed, headers

    def _cleanup(self) -> None:
        now = time.monotonic()
        to_remove = [
            k
            for k, v in self.buckets.items()
            if v.tokens >= v.capacity and (now - v.last_refill) > 3600
        ]
        for k in to_remove:
            del self.buckets[k]


rate_limiter = InMemoryRateLimiter()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware for specific endpoints."""

    ENDPOINT_LIMITS: dict[str, tuple[int, int]] = {
        "/api/v1/auth/login": (5, 1),
        "/api/v1/checkout/orders": (10, 1),
        "/api/v1/whatsapp/handoff": (3, 1),
        "/api/v1/webhooks/payments": (60, 1),
    }

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        for endpoint_pattern, (limit, window) in self.ENDPOINT_LIMITS.items():
            if path.startswith(endpoint_pattern):
                client_ip = request.client.host if request.client else "unknown"
                user_agent = request.headers.get("user-agent", "")[:50]
                identifier = f"{client_ip}:{hash(user_agent) % 10000}"

                auth_header = request.headers.get("authorization", "")
                if auth_header.startswith("Bearer "):
                    identifier = f"user:{auth_header[7:20]}"

                allowed, headers = rate_limiter.check_limit(
                    identifier, endpoint_pattern, limit, window
                )

                if not allowed:
                    return JSONResponse(
                        status_code=429,
                        content={
                            "error": {
                                "code": "RATE_LIMIT_EXCEEDED",
                                "message": "Demasiadas solicitudes. Intente más tarde.",
                                "request_id": getattr(request.state, "request_id", ""),
                            }
                        },
                        headers=headers,
                    )

                response = await call_next(request)
                for k, v in headers.items():
                    response.headers[k] = v
                return response

        return await call_next(request)


def get_rate_limit_dependency(endpoint: str):
    """Create a FastAPI dependency for rate limiting a specific endpoint."""
    from fastapi import Depends, HTTPException

    async def rate_limit_check(request: Request):
        if not settings.RATE_LIMIT_ENABLED:
            return

        limit, window = RateLimitMiddleware.ENDPOINT_LIMITS.get(endpoint, (60, 1))
        client_ip = request.client.host if request.client else "unknown"
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            identifier = f"user:{auth_header[7:20]}"
        else:
            identifier = f"ip:{client_ip}"

        allowed, headers = rate_limiter.check_limit(identifier, endpoint, limit, window)

        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Demasiadas solicitudes. Intente más tarde.",
                headers=headers,
            )

        request.state.rate_limit_headers = headers

    return Depends(rate_limit_check)
