from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_name: str = "DevPath"
    secret_key: str = "devpath-local-dev-secret-key-change-in-production-0123456789abcdef"
    fernet_key: str = ""
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000"

    database_url: str = "sqlite:///./devpath.db"
    redis_url: str = "redis://localhost:6379/0"

    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 14

    sandbox_enabled: bool = True
    sandbox_python_image: str = "devpath-sandbox-python:latest"
    sandbox_node_image: str = "devpath-sandbox-node:latest"
    sandbox_timeout_seconds: int = 10
    sandbox_memory_limit: str = "128m"
    sandbox_cpu_limit: str = "0.5"
    sandbox_pids_limit: int = 64

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    github_client_id: str = ""
    github_client_secret: str = ""
    github_redirect_uri: str = "http://localhost:5173/github/callback"

    @field_validator("database_url")
    @classmethod
    def normalize_db_url(cls, value: str) -> str:
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+psycopg://", 1)
        return value

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def openai_configured(self) -> bool:
        return bool(self.openai_api_key.strip())

    @property
    def github_configured(self) -> bool:
        return bool(self.github_client_id.strip() and self.github_client_secret.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
