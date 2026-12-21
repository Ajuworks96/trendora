from __future__ import annotations

import re
from typing import Annotated, Literal, Optional, Union

from pydantic import BaseModel, Field, field_validator

from app.schemas.creative import (
    CreativeBrief,
    CreativeCategory,
    CreativeSpecification,
    FormatKey,
    LanguageCode,
    VariationStrategy,
)

_SAFE_CSS_COLOR_RE = re.compile(
    r"^(?:transparent|#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|#[0-9a-fA-F]{8}|"
    r"rgb\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*\)|"
    r"rgba\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*(?:0|1|0?\.\d+)\s*\))$"
)
_SAFE_FONT_NAME_RE = re.compile(r"^[A-Za-z0-9 \-]{1,80}$")
_SAFE_ASSET_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,80}$")


def _validate_css_color(value: str) -> str:
    cleaned = value.strip()
    if not _SAFE_CSS_COLOR_RE.match(cleaned):
        raise ValueError(f"Unsafe or unsupported CSS color token: {value!r}")
    return cleaned


def _validate_font_name(value: str) -> str:
    cleaned = value.strip()
    if not _SAFE_FONT_NAME_RE.match(cleaned):
        raise ValueError(f"Unsafe or unsupported font family name: {value!r}")
    return cleaned


# ---------------------------------------------------------------------------
# Curated Style Library Models (packages/styles/styles.v1.json)
# ---------------------------------------------------------------------------


class StyleTypographyRules(BaseModel):
    latin_display: str
    latin_body: str
    malayalam_display: str
    malayalam_body: str
    headline_weight: int = Field(ge=300, le=900)
    display_tracking_em: float = Field(ge=-0.06, le=0.2)


class StyleColorPaletteRules(BaseModel):
    background_hex: str
    surface_hex: str
    text_primary_hex: str
    text_secondary_hex: str
    accent_hex: str
    polarity: Literal["dark", "light", "vibrant", "warm_neutral"]


class StyleCompositionConstraints(BaseModel):
    min_negative_space_pct: int = Field(ge=15, le=65)
    max_decorative_layers: int = Field(ge=0, le=8)
    require_scrim_over_photo: bool
    prefer_letterbox: bool


class StyleImageTreatment(BaseModel):
    preset: Literal[
        "warm_editorial",
        "cinematic_noir",
        "portra_film",
        "highland_fresh",
        "soft_romantic",
        "studio_clean",
    ]
    grayscale: bool = False
    contrast: float = Field(ge=0.5, le=2.0)
    brightness: float = Field(ge=0.5, le=2.0)
    saturation: float = Field(ge=0.0, le=2.0)
    vignette: float = Field(ge=0.0, le=1.0)


class StyleSpacingRules(BaseModel):
    min_gutter_px: int = Field(ge=16, le=96)
    inner_padding_px: int = Field(ge=24, le=128)
    line_height_ml: float = Field(ge=1.35, le=1.9)
    line_height_latin: float = Field(ge=0.95, le=1.6)


class CuratedStyleDefinition(BaseModel):
    style_id: str
    name: str
    category: CreativeCategory
    description: str
    typography_rules: StyleTypographyRules
    color_palette_rules: StyleColorPaletteRules
    composition_constraints: StyleCompositionConstraints
    layout_possibilities: list[str] = Field(min_length=1)
    image_treatment: StyleImageTreatment
    spacing_rules: StyleSpacingRules
    suitable_categories: list[CreativeCategory] = Field(min_length=1)


class StylesResponse(BaseModel):
    schema_version: str = "1.0.0"
    source: str = "curated_in_house"
    styles: list[CuratedStyleDefinition]


# ---------------------------------------------------------------------------
# Engine 04 Asset Ingestion & Reference Analysis Models
# ---------------------------------------------------------------------------


class NormalizedBox(BaseModel):
    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)
    width: float = Field(ge=0.0, le=1.0)
    height: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)
    source: Literal["heuristic_portrait", "user_confirmed", "vision_provider"] = "heuristic_portrait"


class AssetUploadResponse(BaseModel):
    asset_id: str
    asset_type: Literal["user_photo", "reference_design"]
    mime_type: str
    width: int
    height: int
    byte_size: int
    sha256: str
    preview_url: str
    exif_stripped: bool = True
    consent_for_training: bool = False
    face_boxes_normalized: list[NormalizedBox] = Field(default_factory=list)
    low_resolution_warning: bool = False
    reference_analysis: Optional["ReferenceAnalysisResult"] = None


class ReferenceAnalysisResult(BaseModel):
    """Heuristic visual analysis of an uploaded reference (no semantic VLM claims)."""

    provider: Literal["heuristic_cv", "ollama_vlm"] = "heuristic_cv"
    note: str
    extracted_palette_hex: list[str] = Field(min_length=3, max_length=6)
    recommended_background_hex: str
    recommended_surface_hex: str
    recommended_text_primary_hex: str
    recommended_text_secondary_hex: str
    recommended_accent_hex: str
    brightness_polarity: Literal["dark", "light", "warm_neutral", "vibrant"]
    aspect_ratio: float
    dominant_visual_zone: Literal["top", "bottom", "left", "right", "center", "balanced"]
    suggested_composition: Literal[
        "swiss_editorial_grid",
        "full_bleed_atmospheric",
        "asymmetric_split_panel",
        "arched_portrait_frame",
        "polaroid_scrapbook",
        "letterbox_cinema",
    ]


# ---------------------------------------------------------------------------
# Creative Document v1.0.0 Schema Models (matching creative_document.v1.schema.json)
# ---------------------------------------------------------------------------


class PositionPx(BaseModel):
    x: float
    y: float


class DimensionsPx(BaseModel):
    width: float = Field(ge=0)
    height: float = Field(ge=0)


class LayerTransform(BaseModel):
    rotation_deg: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0


class LayerContentLock(BaseModel):
    locked: bool = False
    reason: Optional[str] = None
    locked_string_nfc: Optional[str] = None
    preserve_case: bool = True


class LayerBase(BaseModel):
    layer_id: str
    z_index: int = Field(ge=0)
    group_id: Optional[str] = None
    position: PositionPx
    dimensions: DimensionsPx
    alignment: Literal["left", "center", "right"] = "left"
    opacity: float = Field(ge=0.0, le=1.0, default=1.0)
    transform: LayerTransform = Field(default_factory=LayerTransform)
    content_lock: LayerContentLock = Field(default_factory=LayerContentLock)


class CropSpec(BaseModel):
    mode: Literal["face_safe_cover", "center_cover", "contain"] = "face_safe_cover"
    focal_point: PositionPx = Field(default_factory=lambda: PositionPx(x=0.5, y=0.35))


class MaskSpec(BaseModel):
    shape: Literal["rectangle", "rounded", "arch_top", "oval", "polaroid"] = "rectangle"
    border_radius_px: int = Field(ge=0, default=0)


class ImageLayer(LayerBase):
    type: Literal["image"] = "image"
    asset_id: Optional[str] = None
    image_url: Optional[str] = None
    crop: CropSpec = Field(default_factory=CropSpec)
    mask: MaskSpec = Field(default_factory=MaskSpec)
    treatment: StyleImageTreatment

    @field_validator("asset_id")
    @classmethod
    def check_safe_asset_id(cls, val: Optional[str]) -> Optional[str]:
        if val is not None and not _SAFE_ASSET_ID_RE.match(val):
            raise ValueError("Invalid asset_id format.")
        return val


class GradientSpec(BaseModel):
    kind: Literal["linear", "radial"] = "linear"
    angle_deg: float = Field(ge=-360.0, le=360.0, default=180.0)
    stops: list[str] = Field(min_length=2)

    @field_validator("stops")
    @classmethod
    def check_safe_stops(cls, vals: list[str]) -> list[str]:
        return [_validate_css_color(v) for v in vals]


class GradientLayer(LayerBase):
    type: Literal["gradient"] = "gradient"
    gradient: GradientSpec


class StrokeSpec(BaseModel):
    color: str
    width_px: float = Field(ge=0)

    @field_validator("color")
    @classmethod
    def check_safe_color(cls, val: str) -> str:
        return _validate_css_color(val)


class ShapeLayer(LayerBase):
    type: Literal["shape"] = "shape"
    shape: Literal["rectangle", "pill", "circle", "arch"] = "rectangle"
    fill: str = "transparent"
    stroke: Optional[StrokeSpec] = None
    border_radius_px: int = Field(ge=0, default=0)

    @field_validator("fill")
    @classmethod
    def check_safe_fill(cls, val: str) -> str:
        return _validate_css_color(val)


class FrameLayer(LayerBase):
    type: Literal["frame"] = "frame"
    shape: Literal["rectangle", "arch_top", "polaroid"] = "rectangle"
    fill: str = "transparent"
    stroke: StrokeSpec
    border_radius_px: int = Field(ge=0, default=0)

    @field_validator("fill")
    @classmethod
    def check_safe_fill(cls, val: str) -> str:
        return _validate_css_color(val)


class DecorativeLayer(LayerBase):
    type: Literal["decorative"] = "decorative"
    motif: Literal["hairline_rule", "tape_strip", "corner_mark", "dot_accent"]
    fill: str
    border_radius_px: int = Field(ge=0, default=0)

    @field_validator("fill")
    @classmethod
    def check_safe_fill(cls, val: str) -> str:
        return _validate_css_color(val)


class TextLayerTypography(BaseModel):
    font_family: str
    fallback_families: list[str] = Field(default_factory=list)
    font_size_px: int = Field(ge=12, le=240)
    font_weight: int = Field(ge=100, le=900, default=400)
    line_height: float = Field(ge=0.95, le=2.2)
    letter_spacing_em: float = Field(ge=-0.06, le=0.25, default=0.0)
    color: str
    text_align: Literal["left", "center", "right"] = "left"

    @field_validator("font_family")
    @classmethod
    def check_safe_font(cls, val: str) -> str:
        return _validate_font_name(val)

    @field_validator("fallback_families")
    @classmethod
    def check_safe_fallbacks(cls, vals: list[str]) -> list[str]:
        return [_validate_font_name(v) for v in vals]

    @field_validator("color")
    @classmethod
    def check_safe_color(cls, val: str) -> str:
        return _validate_css_color(val)


class TextLayer(LayerBase):
    type: Literal["text"] = "text"
    role: Literal["eyebrow", "headline", "supporting_text", "footer_badge"]
    text: str
    wrapped_lines: list[str] = Field(default_factory=list)
    estimated_text_height_px: float = Field(ge=0.0, default=0.0)
    typography: TextLayerTypography


CreativeLayer = Annotated[
    Union[ImageLayer, GradientLayer, ShapeLayer, FrameLayer, DecorativeLayer, TextLayer],
    Field(discriminator="type"),
]


class CanvasBackground(BaseModel):
    type: Literal["solid", "linear_gradient"] = "solid"
    colors: list[str] = Field(min_length=1)
    angle_deg: float = Field(ge=-360.0, le=360.0, default=180.0)

    @field_validator("colors")
    @classmethod
    def check_safe_colors(cls, vals: list[str]) -> list[str]:
        return [_validate_css_color(v) for v in vals]


class GridCropBoxPx(BaseModel):
    x: int
    y: int
    width: int
    height: int


class DocumentSafeArea(BaseModel):
    top: int = Field(ge=0)
    right: int = Field(ge=0)
    bottom: int = Field(ge=0)
    left: int = Field(ge=0)
    grid_crop_box: Optional[GridCropBoxPx] = None


class CanvasSpec(BaseModel):
    format_key: FormatKey
    width: int = Field(ge=100, le=2500)
    height: int = Field(ge=100, le=2500)
    unit: Literal["px"] = "px"
    background: CanvasBackground
    safe_area: DocumentSafeArea


class DocumentLanguage(BaseModel):
    primary: LanguageCode
    scripts_detected: list[str] = Field(default_factory=list)
    is_code_mixed: bool = False


class StylePaletteConfig(BaseModel):
    primary_bg: str
    surface: str
    text_primary: str
    text_secondary: str
    accent: str


class FontPairingConfig(BaseModel):
    display: str
    body: str
    latin_fallback: str


class DocumentStyleConfig(BaseModel):
    style_id: str
    composition_family: str
    palette: StylePaletteConfig
    font_pairing: FontPairingConfig


class DocumentAssetRef(BaseModel):
    asset_id: str
    role: Literal["subject_photo", "reference_design", "procedural_backdrop"]
    preserve_face: bool = True
    face_boxes_normalized: list[NormalizedBox] = Field(default_factory=list)
    original_width: int = Field(ge=1)
    original_height: int = Field(ge=1)


class ExportCapabilities(BaseModel):
    png: bool = True
    jpeg: bool = True
    svg: bool = False
    svg_disabled_reason: Optional[str] = "Contains raster photograph layer; vector-only SVG disabled."
    milestone_status: str = "Milestone 04 Playwright Chromium PNG/JPEG export active."


class DocumentValidationChecks(BaseModel):
    schema_valid: bool = True
    resolution_exact: bool = True
    safe_area_compliant: bool = True
    no_text_group_overlaps: bool = True
    no_text_overflow: bool = True
    text_lock_verified: bool = True
    face_avoidance_verified: bool = True
    reel_grid_crop_verified: bool = True
    fonts_verified: bool = True
    fonts_loaded: bool = False
    required_content_present: bool = True
    estimated_text_fit: bool = True
    contrast_min_ratio: Optional[float] = None


class DocumentValidationResults(BaseModel):
    passed: bool = True
    stage: Literal["layout_engine_m3", "quality_inspector_m4"] = "layout_engine_m3"
    attempts_used: int = 1
    checks: DocumentValidationChecks = Field(default_factory=DocumentValidationChecks)
    warnings: list[str] = Field(default_factory=list)


class CreativeDocument(BaseModel):
    """Renderer-independent versioned Creative Document v1.0.0."""

    schema_version: Literal["1.0.0"] = "1.0.0"
    document_id: str = Field(..., min_length=1)
    request_id: str = Field(..., min_length=1)
    variation_index: Literal[1, 2, 3]
    variation_strategy: VariationStrategy
    design_rationale: str = ""
    canvas: CanvasSpec
    design_category: CreativeCategory
    language: DocumentLanguage
    style_config: DocumentStyleConfig
    assets: list[DocumentAssetRef] = Field(default_factory=list)
    layers: list[CreativeLayer] = Field(default_factory=list)
    export_capabilities: ExportCapabilities = Field(default_factory=ExportCapabilities)
    validation_results: DocumentValidationResults = Field(default_factory=DocumentValidationResults)


def parse_creative_document(raw: dict[str, object]) -> CreativeDocument:
    """Parse and strictly validate a raw dict into CreativeDocument v1.0.0."""
    return CreativeDocument.model_validate(raw)


# ---------------------------------------------------------------------------
# Compose Endpoint Contracts (/api/v1/creatives/compose)
# ---------------------------------------------------------------------------


class ComposeRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=1200)
    format_key: Literal[
        "auto",
        "instagram_story",
        "instagram_portrait",
        "instagram_square",
        "whatsapp_status",
        "reel_cover",
        "landscape",
    ] = "auto"
    style_id: Optional[str] = None
    exact_text: Optional[str] = Field(default=None, max_length=500)
    text_lock: Literal["auto", "force", "off"] = "auto"
    photo_asset_id: Optional[str] = None
    reference_asset_id: Optional[str] = None
    has_user_photo: bool = False
    has_reference_design: bool = False
    preserve_face: bool = True


class ComposeResponse(BaseModel):
    request_id: str
    brief: CreativeBrief
    variations: list[CreativeSpecification] = Field(min_length=3, max_length=3)
    documents: list[CreativeDocument] = Field(min_length=3, max_length=3)
    applied_style: CuratedStyleDefinition
    reference_analysis: Optional[ReferenceAnalysisResult] = None
    requested_provider: Literal["rules", "ollama", "auto"]
    active_provider: Literal["rules", "ollama"]
    persisted_to_db: bool = False


# ---------------------------------------------------------------------------
# Export Endpoint Contracts (/api/v1/creatives/export)
# ---------------------------------------------------------------------------


class ExportRequest(BaseModel):
    document: CreativeDocument
    format: Literal["png", "jpeg", "svg"] = "png"
    locked_segments: list[str] = Field(default_factory=list)


class ExportResponse(BaseModel):
    export_id: str
    document_id: str
    format: Literal["png", "jpeg", "svg"]
    mime_type: str
    width: int
    height: int
    byte_size: int
    download_url: str
    preview_url: str
    validation_results: DocumentValidationResults
    repaired_document: CreativeDocument
    persisted_to_db: bool = False
