from __future__ import annotations

import hashlib
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.logging import get_logger

if TYPE_CHECKING:
    pass

logger = get_logger(__name__)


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


class BaseRateLimiter(ABC):
    """Abstract base class for rate limiter backends."""

    @abstractmethod
    def check_limit(
        self,
        identifier: str,
        endpoint: str,
        limit: int,
        window_minutes: int = 1,
    ) -> tuple[bool, dict]:
        """Check and consume rate limit. Returns (allowed, headers)."""
        ...

    @abstractmethod
    def close(self) -> None:
        """Clean up resources."""
        ...


class InMemoryRateLimiter(BaseRateLimiter):
    """In-memory rate limiter with per-key buckets.

    Suitable for single-process deployments and local development.
    NOT suitable for multi-instance deployments (use RedisRateLimiter instead).
    """

    def __init__(self):
        self.buckets: dict[str, RateLimitBucket] = {}
        self._cleanup_threshold = 10000

    def _get_key(self, identifier: str, endpoint: str) -> str:
        return f"{identifier}:{endpoint}"

    def _get_or_create_bucket(self, key: str, limit: int, window_minutes: int) -> RateLimitBucket:
        """Get existing bucket or create new one with correct initial capacity."""
        if key not in self.buckets:
            # Initialize with correct capacity and full tokens
            self.buckets[key] = RateLimitBucket(
                tokens=float(limit),
                capacity=limit,
                refill_rate=limit / window_minutes,
            )
        else:
            bucket = self.buckets[key]
            # Update capacity/refill_rate if they changed
            if bucket.capacity != limit or bucket.refill_rate != limit / window_minutes:
                bucket.capacity = limit
                bucket.refill_rate = limit / window_minutes
        return self.buckets[key]

    def check_limit(
        self,
        identifier: str,
        endpoint: str,
        limit: int,
        window_minutes: int = 1,
    ) -> tuple[bool, dict]:
        if not settings.RATE_LIMIT_ENABLED:
            return True, {
                "X-RateLimit-Limit": str(limit),
                "X-RateLimit-Remaining": str(limit),
                "X-RateLimit-Reset": str(int(time.time() + window_minutes * 60)),
            }

        key = self._get_key(identifier, endpoint)
        bucket = self._get_or_create_bucket(key, limit, window_minutes)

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

    def close(self) -> None:
        self.buckets.clear()

    def reset(self) -> None:
        """Reset all buckets (for testing)."""
        self.buckets.clear()


class RedisRateLimiter(BaseRateLimiter):
    """Redis-backed distributed rate limiter.

    Uses Redis sorted sets for sliding window rate limiting.
    Suitable for multi-instance deployments (Cloud Run, Kubernetes, etc.).
    """

    def __init__(self, redis_url: str):
        try:
            import redis
        except ImportError as e:
            raise RuntimeError(
                "redis-py package required for RedisRateLimiter. Install with: pip install redis"
            ) from e

        self._redis = redis.from_url(redis_url, decode_responses=True)
        self._script_sha: str | None = None
        self._lua_script = """
        local key = KEYS[1]
        local limit = tonumber(ARGV[1])
        local window_sec = tonumber(ARGV[2])
        local now = tonumber(ARGV[3])
        local window_start = now - window_sec

        redis.call('ZREMRANGEBYSCORE', key, '-inf', window_start)
        local current = redis.call('ZCARD', key)

        if current >= limit then
            local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
            local retry_after = 0
            if #oldest > 0 then
                retry_after = math.ceil(oldest[2] + window_sec - now)
            end
            return {0, current, retry_after}
        end

        redis.call('ZADD', key, now, now .. '-' .. math.random(1000000))
        redis.call('EXPIRE', key, window_sec + 1)
        return {1, current + 1, 0}
        """

    def _get_script_sha(self) -> str:
        if self._script_sha is None:
            self._script_sha = self._redis.script_load(self._lua_script)
        return self._script_sha

    def _get_key(self, identifier: str, endpoint: str) -> str:
        return f"ratelimit:{identifier}:{endpoint}"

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
        window_sec = window_minutes * 60
        now = time.time()

        try:
            result = self._redis.evalsha(
                self._get_script_sha(),
                1,
                key,
                str(limit),
                str(window_sec),
                str(now),
            )
            allowed = bool(result[0])
            current = int(result[1])
            retry_after = float(result[2])

            headers = {
                "X-RateLimit-Limit": str(limit),
                "X-RateLimit-Remaining": str(max(0, limit - current)),
                "X-RateLimit-Reset": str(int(now + (retry_after if not allowed else window_sec))),
            }

            if not allowed:
                headers["Retry-After"] = str(int(retry_after) + 1)

            return allowed, headers

        except Exception as e:
            logger.error("redis_rate_limit_error", error=str(e), key=key)
            return True, {}

    def close(self) -> None:
        try:
            self._redis.close()
        except Exception:
            pass


def _create_rate_limiter() -> BaseRateLimiter:
    """Factory function to create the appropriate rate limiter based on configuration."""
    redis_url = settings.RATE_LIMIT_REDIS_URL.strip()
    if redis_url:
        logger.info(
            "rate_limiter_initialized",
            backend="redis",
            url=redis_url.split("@")[-1] if "@" in redis_url else redis_url,
        )
        return RedisRateLimiter(redis_url)
    else:
        logger.info("rate_limiter_initialized", backend="memory")
        return InMemoryRateLimiter()


# Global rate limiter instance (initialized on first use)
_rate_limiter: BaseRateLimiter | None = None


def get_rate_limiter() -> BaseRateLimiter:
    """Get or create the global rate limiter instance."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = _create_rate_limiter()
    return _rate_limiter


def reset_rate_limiter() -> None:
    """Reset the global rate limiter instance (for testing)."""
    global _rate_limiter
    if _rate_limiter is not None:
        _rate_limiter.close()
        _rate_limiter = None


def _get_client_ip(request: Request) -> str:
    """Extract client IP safely, respecting trusted proxy configuration.

    When TRUSTED_PROXY_COUNT > 0, we trust the X-Forwarded-For header
    from the last N proxies. Otherwise, we use request.client.host directly.

    This prevents IP spoofing when not behind a trusted proxy.
    """
    proxy_count = settings.TRUSTED_PROXY_COUNT
    if proxy_count <= 0:
        return request.client.host if request.client else "unknown"

    xff = request.headers.get("x-forwarded-for", "")
    if not xff:
        return request.client.host if request.client else "unknown"

    ips = [ip.strip() for ip in xff.split(",")]
    idx = max(0, len(ips) - proxy_count - 1)
    return ips[idx] if idx < len(ips) else (request.client.host if request.client else "unknown")


def _get_identifier(request: Request) -> str:
    """Generate a stable, deterministic rate limit identifier for the request.

    Priority:
    1. Authenticated user (from JWT token prefix) - most precise
    2. Client IP + hashed User-Agent - for anonymous requests

    Uses SHA256 for stable hashing (not Python's salted hash()).
    """
    auth_header = request.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        token_prefix = auth_header[7:23]
        return f"user:{hashlib.sha256(token_prefix.encode()).hexdigest()[:16]}"

    client_ip = _get_client_ip(request)
    user_agent = request.headers.get("user-agent", "")[:100]

    ua_hash = hashlib.sha256(user_agent.encode()).hexdigest()[:8]
    return f"ip:{client_ip}:{ua_hash}"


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
                identifier = _get_identifier(request)
                limiter = get_rate_limiter()

                allowed, headers = limiter.check_limit(identifier, endpoint_pattern, limit, window)

                if not allowed:
                    logger.warning(
                        "rate_limit_exceeded",
                        identifier=identifier,
                        endpoint=endpoint_pattern,
                        limit=limit,
                        window=window,
                    )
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
        identifier = _get_identifier(request)
        limiter = get_rate_limiter()

        allowed, headers = limiter.check_limit(identifier, endpoint, limit, window)

        if not allowed:
            logger.warning(
                "rate_limit_exceeded",
                identifier=identifier,
                endpoint=endpoint,
                limit=limit,
                window=window,
            )
            raise HTTPException(
                status_code=429,
                detail="Demasiadas solicitudes. Intente más tarde.",
                headers=headers,
            )

        request.state.rate_limit_headers = headers

    return Depends(rate_limit_check)


# For backwards compatibility and testing
rate_limiter = get_rate_limiter()
