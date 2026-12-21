from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    """Application settings loaded from environment variables with CPU-safe defaults."""

    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "TRENDORA AI"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_version: str = "0.1.0-m1"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Configurable VPS Hardware Profile & Resource Limits
    vps_profile: Literal["tier_lite", "tier_standard", "tier_pro"] = "tier_lite"
    uvicorn_workers: int = Field(default=1, ge=1, le=16)
    max_render_concurrency: int = Field(default=1, ge=1, le=8)
    chromium_memory_limit_mb: int = Field(default=512, ge=256, le=4096)
    chromium_recycle_after_jobs: int = Field(default=50, ge=5, le=500)
    chromium_executable_path: Optional[str] = None
    job_timeout_seconds: int = Field(default=45, ge=10, le=300)
    max_variation_retries: int = Field(default=2, ge=0, le=5)

    # PostgreSQL Connection
    database_url: str = "postgresql+psycopg://trendora:trendora@127.0.0.1:5433/trendora"

    # Storage & Privacy Retention
    storage_backend: Literal["local"] = "local"
    storage_root: str = str(REPO_ROOT / ".local" / "storage")
    font_dir: str = str(REPO_ROOT / "packages" / "fonts")
    schemas_dir: str = str(REPO_ROOT / "packages" / "schemas")
    styles_dir: str = str(REPO_ROOT / "packages" / "styles")
    max_upload_mb: int = Field(default=15, ge=1, le=50)
    max_image_pixels: int = Field(default=36_000_000, ge=1_000_000, le=100_000_000)
    asset_retention_hours: int = Field(default=24, ge=1, le=720)
    export_retention_hours: int = Field(default=72, ge=1, le=720)
    daily_gen_limit_per_ip: int = Field(default=30, ge=1, le=10_000)

    # Hybrid AI Providers (Zero mandatory paid APIs)
    llm_provider: Literal["rules", "ollama", "auto"] = "rules"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:1.7b"
    ollama_timeout_seconds: int = Field(default=15, ge=2, le=120)

    vision_provider: Literal["heuristic_cv", "ollama_vlm"] = "heuristic_cv"
    enable_rembg: bool = False

    @field_validator("storage_root", "font_dir", "schemas_dir", "styles_dir", mode="before")
    @classmethod
    def resolve_relative_paths(cls, value: str) -> str:
        path = Path(value)
        if not path.is_absolute():
            return str((REPO_ROOT / path).resolve())
        return str(path)

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

    @property
    def storage_path(self) -> Path:
        return Path(self.storage_root)

    @property
    def fonts_path(self) -> Path:
        return Path(self.font_dir)

    @property
    def schemas_path(self) -> Path:
        return Path(self.schemas_dir)

    @property
    def styles_path(self) -> Path:
        return Path(self.styles_dir)


@lru_cache
def get_settings() -> Settings:
    return Settings()
