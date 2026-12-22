"""Environment-based configuration for Product Service."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "product-service"
    log_level: str = "INFO"

    # MongoDB (product_db)
    mongo_host: str = "127.0.0.1"
    mongo_port: int = 27018
    mongo_root_username: str = ""
    mongo_root_password: str = ""
    mongo_db_name: str = "product_db"
    mongo_uri: str | None = None

    # Redis (product cache + API rate limiting)
    redis_host: str = "127.0.0.1"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0
    redis_url: str | None = None

    # Cache & rate limit settings
    product_cache_ttl_seconds: int = 120
    api_rate_limit: int = 120
    api_rate_window_seconds: int = 60

    @property
    def resolved_mongo_uri(self) -> str:
        if self.mongo_uri:
            return self.mongo_uri
        if self.mongo_root_username and self.mongo_root_password:
            return (
                f"mongodb://{self.mongo_root_username}:{self.mongo_root_password}"
                f"@{self.mongo_host}:{self.mongo_port}/?authSource=admin"
            )
        return f"mongodb://{self.mongo_host}:{self.mongo_port}/"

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
