from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _validate_production_settings(values: dict) -> dict:
    """Validate production settings and reject insecure defaults."""
    app_env = values.get("APP_ENV", "development")
    app_debug = values.get("APP_DEBUG", True)
    secret_key = values.get("SECRET_KEY", "")
    cors_allowed_origins = values.get("CORS_ALLOWED_ORIGINS", "")
    admin_password = values.get("ADMIN_PASSWORD", "")
    payments_enabled_providers = values.get("PAYMENTS_ENABLED_PROVIDERS", [])

    if app_env == "production":
        errors = []

        # Reject APP_DEBUG=true in production
        if app_debug is True:
            errors.append("APP_DEBUG must be false in production (APP_ENV=production)")

        # Reject weak/default SECRET_KEY
        weak_keys = [
            "dev-secret-change-in-production",
            "changeme",
            "change-me",
            "secret",
            "test",
            "default",
        ]
        if any(weak in secret_key.lower() for weak in weak_keys) or len(secret_key) < 32:
            errors.append(
                "SECRET_KEY must be a strong random key (>=32 chars) in production. "
                "Generate with: python -c 'import secrets; print(secrets.token_urlsafe(48))'"
            )

        # Require explicit CORS origins (not localhost)
        if not cors_allowed_origins or "localhost" in cors_allowed_origins:
            errors.append(
                "CORS_ALLOWED_ORIGINS must be explicitly set to production domain(s) "
                "(e.g., https://perfumeseye.mx,https://www.perfumeseye.mx)"
            )

        # Reject weak admin password
        if admin_password in ("CHANGE_ME_LOCAL", "changeme", "admin", "password", "123456"):
            errors.append("ADMIN_PASSWORD must be a strong password in production")

        # Validate payment provider credentials if providers are enabled
        if payments_enabled_providers:
            provider_keys = {
                "mercado_pago": [
                    "MERCADO_PAGO_ACCESS_TOKEN",
                    "MERCADO_PAGO_PUBLIC_KEY",
                    "MERCADO_PAGO_WEBHOOK_SECRET",
                ],
                "conekta": [
                    "CONEKTA_PRIVATE_KEY",
                    "CONEKTA_WEBHOOK_SECRET",
                ],
            }
            for provider in payments_enabled_providers:
                if provider in provider_keys:
                    for key in provider_keys[provider]:
                        val = values.get(key, "")
                        if not val or val.startswith("CHANGE_ME"):
                            errors.append(
                                f"{key} is required when '{provider}' is in PAYMENTS_ENABLED_PROVIDERS "
                                f"and APP_ENV=production"
                            )

        if errors:
            raise ValueError(
                "Production configuration validation failed:\n"
                + "\n".join(f"  - {e}" for e in errors)
            )

    return values


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_NAME: str = "Perfumes EYE"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_TIMEZONE: str = "America/Mexico_City"
    APP_CURRENCY: str = "MXN"

    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_URL: str = "http://localhost:8000"

    POSTGRES_DB: str = "perfumes_eye"
    POSTGRES_USER: str = "perfumes_eye"
    POSTGRES_PASSWORD: str = "CHANGE_ME_LOCAL"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    DATABASE_URL: str = (
        "postgresql+psycopg://perfumes_eye:CHANGE_ME_LOCAL@localhost:5432/perfumes_eye"
    )

    API_V1_PREFIX: str = "/api/v1"

    # Auth / Security
    SECRET_KEY: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15  # 15 minutes
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30  # 30 days

    # Admin bootstrap (optional, for initial admin creation)
    ADMIN_EMAIL: str = "admin@perfumeseye.mx"
    ADMIN_PASSWORD: str = "CHANGE_ME_LOCAL"
    ADMIN_FULL_NAME: str = "Admin User"

    # WhatsApp Business Integration
    WHATSAPP_BUSINESS_PHONE: str = "5216860000000"  # digits only with country code
    WHATSAPP_BRAND_NAME: str = "Perfumes EYE"

    # CORS - Support both localhost and 127.0.0.1 for development
    CORS_ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_LOGIN_PER_MINUTE: int = 5
    RATE_LIMIT_CHECKOUT_PER_MINUTE: int = 10
    RATE_LIMIT_WHATSAPP_PER_MINUTE: int = 3
    RATE_LIMIT_WEBHOOK_PER_MINUTE: int = 60
    RATE_LIMIT_REDIS_URL: str = ""
    TRUSTED_PROXY_COUNT: int = 0

    # Security Headers
    SECURITY_HSTS_ENABLED: bool = False  # Only enable behind HTTPS proxy
    SECURITY_HSTS_MAX_AGE: int = 31536000

    # Payment Providers
    MERCADO_PAGO_ACCESS_TOKEN: str = ""
    MERCADO_PAGO_PUBLIC_KEY: str = ""
    MERCADO_PAGO_WEBHOOK_SECRET: str = ""
    CONEKTA_PRIVATE_KEY: str = ""
    CONEKTA_WEBHOOK_SECRET: str = ""

    # Payment configuration
    PAYMENTS_ENABLED_PROVIDERS: list[str] = []
    PAYMENTS_ENV: str = "sandbox"  # "sandbox" or "production"

    @property
    def CORS_ORIGINS(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ALLOWED_ORIGINS.split(",")]

    @field_validator("PAYMENTS_ENV")
    @classmethod
    def _validate_payments_env(cls, v: str) -> str:
        if v not in ("sandbox", "production"):
            raise ValueError("PAYMENTS_ENV must be 'sandbox' or 'production'")
        return v

    @field_validator("PAYMENTS_ENABLED_PROVIDERS", mode="before")
    @classmethod
    def _parse_enabled_providers(cls, v):
        if isinstance(v, str):
            return [p.strip() for p in v.split(",") if p.strip()]
        return v or []


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Validate on module import (fails fast on bad production config)
_settings = get_settings()
_validate_production_settings(_settings.model_dump())

settings = _settings
