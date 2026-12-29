"""Application configuration loaded from environment variables / .env."""
from __future__ import annotations

from datetime import date
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", str(BACKEND_DIR / ".env")), env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Business Doctor API"
    app_version: str = "1.0.0"
    environment: str = "development"
    api_prefix: str = ""
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'business_doctor.db').as_posix()}"
    redis_url: str | None = None
    task_mode: str = "inline"  # inline | celery. docker-compose sets celery.
    jwt_secret: str = "change-me-in-production-please-use-a-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"
    upload_dir: str = str(BACKEND_DIR / "uploads")
    max_upload_mb: int = 10
    as_of_date: date | None = None
    consent_policy_version: str = "1.0"
    llm_api_base: str | None = None
    llm_api_key: str | None = None
    llm_model: str = "gpt-4o-mini"
    seed_demo: bool = True
    login_rate_limit_per_minute: int = 20
    copilot_rate_limit_per_minute: int = 30

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
