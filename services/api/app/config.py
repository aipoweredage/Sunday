from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class Settings(BaseModel):
    """Runtime configuration loaded from environment variables.

    V0.1 intentionally defaults to a local SQLite database so the prototype is usable
    without Docker. Postgres + pgvector migrations are included for the production path.
    """

    app_name: str = "STARK X"
    env: str = Field(default_factory=lambda: os.getenv("STARKX_ENV", "development"))
    database_url: str = Field(
        default_factory=lambda: os.getenv(
            "STARKX_DATABASE_URL", "sqlite:///./data/starkx.sqlite3"
        )
    )
    allowed_origins: list[str] = Field(default_factory=list)
    require_confirmation: bool = Field(
        default_factory=lambda: os.getenv("STARKX_REQUIRE_CONFIRMATION", "true").lower()
        in {"1", "true", "yes", "on"}
    )
    timezone: str = Field(default_factory=lambda: os.getenv("STARKX_TIMEZONE", "Asia/Kolkata"))

    default_text_provider: str = Field(
        default_factory=lambda: os.getenv("STARKX_DEFAULT_TEXT_PROVIDER", "local_stub")
    )
    openai_api_key: str | None = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY") or None)
    anthropic_api_key: str | None = Field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY") or None)
    google_api_key: str | None = Field(default_factory=lambda: os.getenv("GOOGLE_API_KEY") or None)
    perplexity_api_key: str | None = Field(default_factory=lambda: os.getenv("PERPLEXITY_API_KEY") or None)
    xai_api_key: str | None = Field(default_factory=lambda: os.getenv("XAI_API_KEY") or None)

    openai_text_model: str = Field(
        default_factory=lambda: os.getenv("STARKX_OPENAI_TEXT_MODEL", "gpt-5.4-mini")
    )
    openai_reasoning_model: str = Field(
        default_factory=lambda: os.getenv("STARKX_OPENAI_REASONING_MODEL", "gpt-5.4")
    )
    openai_realtime_model: str = Field(
        default_factory=lambda: os.getenv("STARKX_OPENAI_REALTIME_MODEL", "gpt-realtime-2.1")
    )

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value: Any) -> list[str]:
        if value:
            return value
        raw = os.getenv("STARKX_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000")
        return [item.strip() for item in raw.split(",") if item.strip()]

    @property
    def is_openai_configured(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def sqlite_path(self) -> Path:
        if self.database_url == "sqlite:///:memory:":
            return Path(":memory:")
        prefix = "sqlite:///"
        if not self.database_url.startswith(prefix):
            raise ValueError(
                "STARK X V0.1 storage currently supports sqlite:/// URLs. "
                "Postgres migration files are included for the production path."
            )
        path = Path(self.database_url[len(prefix) :])
        if not path.is_absolute():
            path = Path.cwd() / path
        return path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
