"""Application configuration, loaded from environment variables / .env file.

Uses pydantic-settings so configuration is validated once at startup and
shared as a cached singleton via `get_settings()`.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings sourced from the environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- OpenAI ---
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")
    enable_web_search: bool = Field(default=True, alias="ENABLE_WEB_SEARCH")
    agent_max_iterations: int = Field(default=6, alias="AGENT_MAX_ITERATIONS")

    # --- Server ---
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")

    # --- Logging ---
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # --- CORS ---
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")

    @field_validator("agent_max_iterations")
    @classmethod
    def _validate_max_iterations(cls, value: int) -> int:
        if value < 1:
            raise ValueError("AGENT_MAX_ITERATIONS must be at least 1")
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        """CORS_ORIGINS as a parsed list, trimmed of whitespace."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def has_openai_key(self) -> bool:
        """Whether an OpenAI API key has been configured at all."""
        return bool(self.openai_api_key and self.openai_api_key != "sk-your-key-here")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (loaded once per process)."""
    return Settings()
