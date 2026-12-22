"""Environment-based configuration for Order Service."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "order-service"
    log_level: str = "INFO"

    # PostgreSQL (order_db)
    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5433
    postgres_user: str = "app_user"
    postgres_password: str = ""
    order_db_name: str = "order_db"
    database_url: str | None = None

    # Redis (order cache + counters + event queue)
    redis_host: str = "127.0.0.1"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0
    redis_url: str | None = None
    order_cache_ttl_seconds: int = 90

    # Product Service HTTPX client
    product_service_url: str = "http://127.0.0.1:8002"
    http_timeout_seconds: float = 5.0

    # JWT verification (must match User Service secret)
    jwt_secret_key: str = "dev-only-change-me-use-env-secret-key-min-32-chars"
    jwt_algorithm: str = "HS256"

    @property
    def postgres_async_url(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.order_db_name}"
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
