from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve .env relative to this file so settings load regardless of the
# process working directory (uvicorn from repo root, pytest, alembic, etc.).
_ENV_FILE = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    database_url: str = "postgresql://postgres:postgres@localhost:5432/ai_study_assistant"
    secret_key: str = "change-me-to-a-long-random-secret"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    openai_api_key: str = ""
    groq_api_key: str = ""
    openrouter_api_key: str = ""
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    cors_origin_regex: str = ""
    environment: str = "development"
    algorithm: str = "HS256"
    upload_dir: str = "uploads"
    max_upload_size_mb: int = 25
    chunk_size: int = 1000
    chunk_overlap: int = 200
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    rag_top_k: int = 5

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
