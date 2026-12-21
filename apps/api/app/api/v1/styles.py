from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.config import get_settings
from app.schemas.document import CuratedStyleDefinition, StylesResponse
from app.services.catalog import load_curated_styles

router = APIRouter(prefix="/styles", tags=["styles"])


@router.get("", response_model=StylesResponse)
def list_curated_styles() -> StylesResponse:
    """Return all 16 manually curated style definitions."""
    settings = get_settings()
    return load_curated_styles(str(settings.styles_path))


@router.get("/{style_id}", response_model=CuratedStyleDefinition)
def retrieve_curated_style(style_id: str) -> CuratedStyleDefinition:
    """Fetch a single curated style rule definition by style_id or category."""
    settings = get_settings()
    catalog = load_curated_styles(str(settings.styles_path))
    normalized = style_id.strip().lower().replace("-", "_")
    for item in catalog.styles:
        if item.style_id == normalized or item.category == normalized:
            return item
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"code": "style_not_found", "message": f"Style '{style_id}' not found."},
    )
