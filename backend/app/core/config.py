from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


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
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Admin bootstrap (optional, for initial admin creation)
    ADMIN_EMAIL: str = "admin@perfumeseye.mx"
    ADMIN_PASSWORD: str = "CHANGE_ME_LOCAL"
    ADMIN_FULL_NAME: str = "Admin User"

    @property
    def CORS_ORIGINS(self) -> list[str]:
        return [self.FRONTEND_URL]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
