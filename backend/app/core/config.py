from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "USA Universal Search Agent"
    app_env: str = "development"
    secret_key: str = "change-me-in-production"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/usa_search"

    redis_url: str = "redis://localhost:6379/0"

    elasticsearch_url: str = "http://localhost:9200"
    elasticsearch_index_prefix: str = "usa_search"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    openai_embedding_model: str = "text-embedding-3-small"

    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    proxy_list: str = ""
    scraping_timeout: int = 30
    max_concurrent_scrapers: int = 5
    user_agent_rotation: bool = True

    rate_limit_requests: int = 100
    rate_limit_window: int = 60

    allowed_origins: str = "http://localhost:3000"

    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 10080

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    @property
    def proxies(self) -> List[str]:
        if not self.proxy_list:
            return []
        return [p.strip() for p in self.proxy_list.split(",") if p.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
