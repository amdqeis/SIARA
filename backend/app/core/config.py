from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Learning Arrafi API"
    app_env: str = "local"
    debug: bool = False
    api_prefix: str = "/api"

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/learning_arrafi"

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    cors_origins: str = "http://localhost:3000"

    storage_dir: Path = Path("storage")
    module_storage_dir: Path = Path("storage/modules")
    public_file_base_url: str = "/static/modules"
    max_module_file_size_mb: int = 20
    upload_dir: Path = Path("storage")
    max_upload_mb: int = 25
    default_daily_chat_limit: int = 20

    ai_provider: str = "stub"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.1-flash"
    gemini_temperature: float = 0.3
    gemini_max_tokens: int = 2048
    gemini_embedding_model: str = "gemini-embedding-001"
    gemini_timeout_seconds: float = 30.0
    gemini_embedding_dimensions: int = 768
    vector_provider: str = "pgvector"

    admin_email: str | None = None
    admin_password: str | None = None
    admin_name: str = "Administrator"

    # SMTP — Report a Problem email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from_name: str = "Learning Arrafi"
    developer_email: str | None = None

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: bool | str) -> bool:
        if isinstance(value, bool):
            return value

        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "on", "debug", "development", "local"}:
            return True
        if normalized in {"0", "false", "no", "off", "release", "production", "prod"}:
            return False

        raise ValueError("DEBUG harus berupa boolean atau environment name yang dikenal.")

    @property
    def storage_absolute_dir(self) -> Path:
        if self.storage_dir.is_absolute():
            return self.storage_dir
        return Path.cwd() / self.storage_dir

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def module_storage_absolute_dir(self) -> Path:
        if self.module_storage_dir.is_absolute():
            return self.module_storage_dir
        return Path.cwd() / self.module_storage_dir

    @property
    def module_storage_relative_dir(self) -> Path:
        try:
            return self.module_storage_absolute_dir.relative_to(self.storage_absolute_dir)
        except ValueError as exc:
            raise ValueError("MODULE_STORAGE_DIR harus berada di dalam STORAGE_DIR.") from exc


@lru_cache
def get_settings() -> Settings:
    return Settings()
