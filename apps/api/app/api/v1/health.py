from __future__ import annotations

from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.db.session import check_database_health
from app.schemas.system import (
    CapabilitiesResponse,
    EngineStatus,
    FontsResponse,
    FormatsResponse,
    HealthResponse,
)
from app.services.catalog import load_bundled_fonts, load_output_formats
from app.services.ollama_probe import check_ollama_available
from app.services.storage import LocalStorageProvider

router = APIRouter(tags=["system"])

MVP_ENGINES: list[EngineStatus] = [
    EngineStatus(id="engine_01", name="Intent Understanding", milestone="Milestone 02", status="scheduled"),
    EngineStatus(id="engine_02", name="AI Creative Director", milestone="Milestone 02", status="scheduled"),
    EngineStatus(id="engine_03", name="Intelligent Layout Engine", milestone="Milestone 03", status="scheduled"),
    EngineStatus(id="engine_04", name="Visual Composition Engine", milestone="Milestone 03", status="scheduled"),
    EngineStatus(id="engine_05", name="Typography Engine", milestone="Milestone 04", status="scheduled"),
    EngineStatus(id="engine_06", name="Creative Quality Inspector", milestone="Milestone 04", status="scheduled"),
    EngineStatus(id="engine_07", name="Export Engine", milestone="Milestone 04", status="scheduled"),
]


@router.get("/health", response_model=HealthResponse)
def health_check(response: Response) -> HealthResponse:
    settings = get_settings()
    db_ok, db_info = check_database_health()
    storage_ok = LocalStorageProvider(settings.storage_path).check_writable()
    fonts_catalog = load_bundled_fonts(str(settings.fonts_path))
    verified_fonts = sum(1 for fam in fonts_catalog.families if fam.license_verified)
    expected_fonts = len(fonts_catalog.families)

    is_healthy = db_ok and storage_ok and verified_fonts == expected_fonts and expected_fonts > 0
    if not is_healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status="ok" if is_healthy else "degraded",
        service="trendora-api",
        version=settings.app_version,
        environment=settings.app_env,
        vps_profile=settings.vps_profile,
        db_ok=db_ok,
        db_latency_ms=db_info.latency_ms,
        db_error=db_info.error if settings.app_env != "production" else None,
        storage_writable=storage_ok,
        fonts_verified_count=verified_fonts,
        fonts_expected_count=expected_fonts,
    )


@router.get("/capabilities", response_model=CapabilitiesResponse)
def get_capabilities() -> CapabilitiesResponse:
    settings = get_settings()
    formats_catalog = load_output_formats(str(settings.schemas_path))
    fonts_catalog = load_bundled_fonts(str(settings.fonts_path))

    ollama_up = False
    if settings.llm_provider in ("ollama", "auto"):
        ollama_up = check_ollama_available(settings.ollama_base_url)

    active_llm: str = "ollama" if (settings.llm_provider in ("ollama", "auto") and ollama_up) else "rules"

    return CapabilitiesResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        vps_profile=settings.vps_profile,
        resource_limits={
            "uvicorn_workers": settings.uvicorn_workers,
            "max_render_concurrency": settings.max_render_concurrency,
            "chromium_memory_limit_mb": settings.chromium_memory_limit_mb,
            "job_timeout_seconds": settings.job_timeout_seconds,
            "daily_gen_limit_per_ip": settings.daily_gen_limit_per_ip,
        },
        llm_configured_provider=settings.llm_provider,
        llm_active_mode="ollama" if active_llm == "ollama" else "rules",
        ollama_reachable=ollama_up,
        ollama_model=settings.ollama_model if active_llm == "ollama" else None,
        vision_mode=settings.vision_provider,
        image_generation_mode="disabled",
        rembg_enabled=settings.enable_rembg,
        max_upload_mb=settings.max_upload_mb,
        retention_hours={
            "assets": settings.asset_retention_hours,
            "exports": settings.export_retention_hours,
        },
        supported_formats=formats_catalog.formats,
        bundled_fonts_count=sum(1 for fam in fonts_catalog.families if fam.license_verified),
        engines=MVP_ENGINES,
    )


@router.get("/formats", response_model=FormatsResponse)
def list_formats() -> FormatsResponse:
    settings = get_settings()
    return load_output_formats(str(settings.schemas_path))


@router.get("/fonts", response_model=FontsResponse)
def list_fonts() -> FontsResponse:
    settings = get_settings()
    return load_bundled_fonts(str(settings.fonts_path))
