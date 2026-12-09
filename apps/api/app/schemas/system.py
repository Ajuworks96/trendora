from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class GridCropBox(BaseModel):
    x: int
    y: int
    width: int
    height: int


class SafeAreaSpec(BaseModel):
    top: int
    right: int
    bottom: int
    left: int
    grid_crop_box: Optional[GridCropBox] = None


class OutputFormatSpec(BaseModel):
    key: str
    label: str
    width: int
    height: int
    aspect_ratio: str
    safe_area: SafeAreaSpec
    notes: str


class FontFileEntry(BaseModel):
    filename: str
    relative_path: str
    bytes: int
    sha256: str
    variable: bool
    present_on_disk: bool = True


class FontFamilyInfo(BaseModel):
    slug: str
    family: str
    scripts: list[str]
    license: str
    license_verified: bool
    files: list[FontFileEntry]


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    version: str
    environment: str
    vps_profile: str
    db_ok: bool
    db_latency_ms: float
    db_error: Optional[str] = None
    storage_writable: bool
    fonts_verified_count: int
    fonts_expected_count: int


class EngineStatus(BaseModel):
    id: str
    name: str
    milestone: str
    status: Literal["ready", "foundation_only", "scheduled"]


class CapabilitiesResponse(BaseModel):
    app_name: str
    version: str
    vps_profile: str
    resource_limits: dict[str, int]
    llm_configured_provider: Literal["rules", "ollama", "auto"]
    llm_active_mode: Literal["rules", "ollama"]
    ollama_reachable: bool
    ollama_model: Optional[str] = None
    vision_mode: Literal["heuristic_cv", "ollama_vlm"]
    image_generation_mode: Literal["disabled"]
    rembg_enabled: bool
    max_upload_mb: int
    retention_hours: dict[str, int]
    supported_formats: list[OutputFormatSpec] = Field(default_factory=list)
    bundled_fonts_count: int
    engines: list[EngineStatus]


class FormatsResponse(BaseModel):
    schema_version: str
    formats: list[OutputFormatSpec]


class FontsResponse(BaseModel):
    license_standard: str
    families: list[FontFamilyInfo]
