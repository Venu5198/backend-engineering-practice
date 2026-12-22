"""Environment-based configuration for User Service."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "user-service"
    log_level: str = "INFO"

    # PostgreSQL (user_db)
    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5433
    postgres_user: str = "app_user"
    postgres_password: str = ""
    user_db_name: str = "user_db"
    database_url: str | None = None

    # Redis (rate limiting + refresh token store)
    redis_host: str = "127.0.0.1"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0
    redis_url: str | None = None

    # JWT auth (must be provided via environment in real deployments)
    jwt_secret_key: str = "dev-only-change-me-use-env-secret-key-min-32-chars"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Rate limits
    login_rate_limit: int = 5
    login_rate_window_seconds: int = 60

    @property
    def postgres_async_url(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.user_db_name}"
        )

    @property
    def resolved_redis_url(self) -> str:
        if self.redis_url:
            return self.redis_url
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
