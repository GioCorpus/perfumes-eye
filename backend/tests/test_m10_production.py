"""M10 Production Configuration & Bootstrap Tests"""

import os

import pytest

# Ensure test environment
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")


class TestProductionConfigValidation:
    """Test production configuration validation in app.core.config"""

    def test_development_mode_allows_weak_secrets(self):
        """Development mode should allow default weak secrets."""
        from app.core.config import _validate_production_settings

        values = {
            "APP_ENV": "development",
            "APP_DEBUG": True,
            "SECRET_KEY": "dev-secret-change-in-production",
            "CORS_ALLOWED_ORIGINS": "http://localhost:5173",
            "ADMIN_PASSWORD": "CHANGE_ME_LOCAL",
        }
        result = _validate_production_settings(values)
        assert result == values

    def test_production_rejects_app_debug_true(self):
        """Production mode should reject APP_DEBUG=True."""
        from app.core.config import _validate_production_settings

        values = {
            "APP_ENV": "production",
            "APP_DEBUG": True,
            "SECRET_KEY": "strong-random-key-here-123456789012",
            "CORS_ALLOWED_ORIGINS": "https://example.com",
            "ADMIN_PASSWORD": "StrongPass123",
        }
        with pytest.raises(ValueError, match="APP_DEBUG must be false"):
            _validate_production_settings(values)

    def test_production_rejects_weak_secret_key(self):
        """Production mode should reject weak/default SECRET_KEY."""
        from app.core.config import _validate_production_settings

        weak_keys = [
            "dev-secret-change-in-production",
            "changeme",
            "secret",
            "test",
            "short",
        ]
        for weak_key in weak_keys:
            values = {
                "APP_ENV": "production",
                "APP_DEBUG": False,
                "SECRET_KEY": weak_key,
                "CORS_ALLOWED_ORIGINS": "https://example.com",
                "ADMIN_PASSWORD": "StrongPass123",
            }
            with pytest.raises(ValueError, match="SECRET_KEY must be a strong random key"):
                _validate_production_settings(values)

    def test_production_rejects_short_secret_key(self):
        """Production mode should reject SECRET_KEY < 32 chars."""
        from app.core.config import _validate_production_settings

        values = {
            "APP_ENV": "production",
            "APP_DEBUG": False,
            "SECRET_KEY": "short-key",
            "CORS_ALLOWED_ORIGINS": "https://example.com",
            "ADMIN_PASSWORD": "StrongPass123",
        }
        with pytest.raises(ValueError, match="SECRET_KEY must be a strong random key"):
            _validate_production_settings(values)

    def test_production_rejects_localhost_cors(self):
        """Production mode should reject localhost in CORS."""
        from app.core.config import _validate_production_settings

        values = {
            "APP_ENV": "production",
            "APP_DEBUG": False,
            "SECRET_KEY": "strong-random-key-here-123456789012",
            "CORS_ALLOWED_ORIGINS": "https://example.com,http://localhost:5173",
            "ADMIN_PASSWORD": "StrongPass123",
        }
        with pytest.raises(ValueError, match="CORS_ALLOWED_ORIGINS must be explicitly set"):
            _validate_production_settings(values)
