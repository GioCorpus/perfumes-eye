import hashlib

import pytest

from app.core.config import get_settings
from app.core.rate_limit import (
    InMemoryRateLimiter,
    _get_client_ip,
    _get_identifier,
    reset_rate_limiter,
)


@pytest.fixture(autouse=True)
def _reset_rate_limiter_and_settings():
    """Reset rate limiter singleton and settings cache before each test."""
    reset_rate_limiter()
    get_settings.cache_clear()
    yield
    reset_rate_limiter()
    get_settings.cache_clear()


@pytest.fixture
def settings_with_rate_limit(monkeypatch):
    """Fixture to enable rate limiting for tests."""
    import app.core.rate_limit as rate_limit_module
    from app.core.config import settings as settings_module

    # Patch both the config module and the rate_limit module's reference
    monkeypatch.setattr(settings_module, "RATE_LIMIT_ENABLED", True)
    monkeypatch.setattr(rate_limit_module, "settings", settings_module)
    return settings_module


@pytest.fixture
def settings_with_proxy(monkeypatch):
    """Fixture to configure trusted proxy for tests."""
    import app.core.rate_limit as rate_limit_module
    from app.core.config import settings as settings_module

    def _set_proxy(count: int):
        monkeypatch.setattr(settings_module, "TRUSTED_PROXY_COUNT", count)
        monkeypatch.setattr(rate_limit_module, "settings", settings_module)
        return settings_module

    return _set_proxy


class TestInMemoryRateLimiter:
    """Tests for the in-memory rate limiter implementation."""

    def test_allows_requests_under_limit(self, settings_with_rate_limit):
        limiter = InMemoryRateLimiter()
        allowed, headers = limiter.check_limit("test_client", "/test", limit=5, window_minutes=1)
        assert allowed is True
        assert headers["X-RateLimit-Limit"] == "5"
        assert headers["X-RateLimit-Remaining"] == "4"

    def test_blocks_requests_over_limit(self, settings_with_rate_limit):
        limiter = InMemoryRateLimiter()
        for _ in range(5):
            allowed, _ = limiter.check_limit("test_client", "/test", limit=5, window_minutes=1)
            assert allowed is True
        allowed, headers = limiter.check_limit("test_client", "/test", limit=5, window_minutes=1)
        assert allowed is False
        assert "Retry-After" in headers

    def test_separate_buckets_per_identifier(self, settings_with_rate_limit):
        limiter = InMemoryRateLimiter()
        for _ in range(5):
            limiter.check_limit("client_a", "/test", limit=5, window_minutes=1)
        allowed, _ = limiter.check_limit("client_b", "/test", limit=5, window_minutes=1)
        assert allowed is True

    def test_separate_buckets_per_endpoint(self, settings_with_rate_limit):
        limiter = InMemoryRateLimiter()
        for _ in range(5):
            limiter.check_limit("client", "/endpoint_a", limit=5, window_minutes=1)
        allowed, _ = limiter.check_limit("client", "/endpoint_b", limit=5, window_minutes=1)
        assert allowed is True

    def test_respects_rate_limit_disabled(self, monkeypatch):
        from app.core.config import settings as settings_module

        monkeypatch.setattr(settings_module, "RATE_LIMIT_ENABLED", False)
        limiter = InMemoryRateLimiter()
        for _ in range(100):
            allowed, _ = limiter.check_limit("test", "/test", limit=5, window_minutes=1)
            assert allowed is True


class TestRateLimitIdentifier:
    """Tests for the deterministic identifier generation."""

    def test_user_identifier_from_bearer_token(self):
        from starlette.requests import Request

        scope = {
            "type": "http",
            "method": "GET",
            "path": "/test",
            "headers": [(b"authorization", b"Bearer abcdefghijklmnopqrstuvwxyz")],
            "client": ("127.0.0.1", 12345),
        }
        request = Request(scope)

        identifier = _get_identifier(request)
        assert identifier.startswith("user:")
        token_prefix = "abcdefghijklmnop"
        expected_hash = hashlib.sha256(token_prefix.encode()).hexdigest()[:16]
        assert identifier == f"user:{expected_hash}"

    def test_anonymous_identifier_uses_ip_and_ua_hash(self):
        from starlette.requests import Request

        scope = {
            "type": "http",
            "method": "GET",
            "path": "/test",
            "headers": [(b"user-agent", b"TestAgent/1.0")],
            "client": ("192.168.1.100", 12345),
        }
        request = Request(scope)

        identifier = _get_identifier(request)
        assert identifier.startswith("ip:192.168.1.100:")
        ua_hash = hashlib.sha256(b"TestAgent/1.0").hexdigest()[:8]
        assert identifier == f"ip:192.168.1.100:{ua_hash}"


class TestClientIPExtraction:
    """Tests for client IP extraction with trusted proxy support."""

    def test_direct_client_ip_when_no_trusted_proxy(self, settings_with_proxy):
        from starlette.requests import Request

        settings_with_proxy(0)
        scope = {
            "type": "http",
            "method": "GET",
            "path": "/test",
            "headers": [(b"x-forwarded-for", b"10.0.0.1, 10.0.0.2")],
            "client": ("192.168.1.50", 12345),
        }
        request = Request(scope)
        ip = _get_client_ip(request)
        assert ip == "192.168.1.50"

    def test_xff_with_one_trusted_proxy(self, settings_with_proxy):
        from starlette.requests import Request

        settings_with_proxy(1)
        scope = {
            "type": "http",
            "method": "GET",
            "path": "/test",
            "headers": [(b"x-forwarded-for", b"203.0.113.195, 10.0.0.1")],
            "client": ("10.0.0.1", 12345),
        }
        request = Request(scope)
        ip = _get_client_ip(request)
        assert ip == "203.0.113.195"

    def test_xff_with_two_trusted_proxies(self, settings_with_proxy):
        from starlette.requests import Request

        settings_with_proxy(2)
        scope = {
            "type": "http",
            "method": "GET",
            "path": "/test",
            "headers": [(b"x-forwarded-for", b"203.0.113.195, 10.0.0.1, 10.0.0.2")],
            "client": ("10.0.0.2", 12345),
        }
        request = Request(scope)
        ip = _get_client_ip(request)
        assert ip == "203.0.113.195"
