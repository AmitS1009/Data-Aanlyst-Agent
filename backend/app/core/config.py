from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "development"
    api_base_url: str = "http://localhost:8000"
    cors_origins: list[str] = ["http://localhost:3000"]

    database_url: str = "postgresql+psycopg://postgres:postgres@postgres:5432/analyst_agents"
    redis_url: str = "redis://redis:6379/0"

    jwt_secret_key: SecretStr = Field(default=SecretStr("change-me-in-production"))
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30
    refresh_token_days: int = 14

    storage_backend: str = "local"
    local_storage_path: Path = Path("/data/uploads")
    s3_endpoint_url: AnyHttpUrl | None = None
    s3_bucket: str | None = None
    s3_access_key_id: SecretStr | None = None
    s3_secret_access_key: SecretStr | None = None

    default_llm_provider: str = "openai"
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    gemini_api_key: SecretStr | None = None
    groq_api_key: SecretStr | None = None
    ollama_base_url: str = "http://ollama:11434"
    llm_model: str = "gpt-4.1-mini"

    sandbox_image: str = "data-analyst-sandbox:latest"
    sandbox_timeout_seconds: int = 30
    sandbox_memory: str = "512m"
    sandbox_cpus: str = "1.0"

    max_upload_mb: int = 250
    pii_sample_rows: int = 1000

    otlp_endpoint: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
