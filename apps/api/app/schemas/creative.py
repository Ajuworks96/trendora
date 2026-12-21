from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

LanguageCode = Literal["en", "ml", "manglish", "mixed"]

CreativeCategory = Literal[
    "cinematic",
    "minimal_luxury",
    "editorial",
    "retro_film",
    "magazine_cover",
    "scrapbook",
    "modern_typography",
    "malayalam_quotes",
    "romantic",
    "birthday",
    "travel",
    "fashion",
    "product_advertising",
    "personal_branding",
    "business_promotion",
    "nostalgia",
]

FormatKey = Literal[
    "instagram_story",
    "instagram_portrait",
    "instagram_square",
    "whatsapp_status",
    "reel_cover",
    "landscape",
]

EmotionalTone = Literal[
    "warm",
    "romantic",
    "luxurious",
    "celebratory",
    "bold",
    "nostalgic",
    "calm",
    "cinematic",
    "professional",
    "playful",
]

IntentType = Literal[
    "quote_card",
    "photo_story",
    "birthday_wish",
    "romantic_story",
    "product_ad",
    "business_promo",
    "personal_brand",
    "magazine_cover",
    "travel_memory",
    "make_it_mine",
    "creative_poster",
]

VariationStrategy = Literal["editorial_clarity", "visual_storyteller", "bold_poster"]


class ProtectedEntities(BaseModel):
    phones: list[str] = Field(default_factory=list)
    prices: list[str] = Field(default_factory=list)
    urls: list[str] = Field(default_factory=list)
    handles: list[str] = Field(default_factory=list)
    names: list[str] = Field(default_factory=list)


class TextLockSpec(BaseModel):
    enabled: bool = False
    mode: Literal["auto", "forced", "off"] = "auto"
    locked_segments: list[str] = Field(default_factory=list)
    protected_entities: ProtectedEntities = Field(default_factory=ProtectedEntities)


class CreativeBrief(BaseModel):
    """Structured output from Engine 01 (Intent Understanding)."""

    prompt_raw: str
    intent: IntentType
    category: CreativeCategory
    language: LanguageCode
    scripts_detected: list[str] = Field(default_factory=list)
    emotional_tone: EmotionalTone
    target_platform: Literal["instagram", "whatsapp", "general"]
    output_format: FormatKey
    visual_style_id: str
    color_preferences: list[str] = Field(default_factory=list)
    has_user_photo: bool = False
    has_reference_design: bool = False
    face_preservation_required: bool = False
    text_lock: TextLockSpec = Field(default_factory=TextLockSpec)
    extracted_copy: dict[str, str] = Field(default_factory=dict)
    intelligence_provider: Literal["rules", "ollama"] = "rules"
    safety_blocked: bool = False
    safety_reason: Optional[str] = None


class TypographyDirection(BaseModel):
    display_font: str
    body_font: str
    latin_companion: str
    headline_scale_ratio: float = Field(ge=1.5, le=5.0)
    line_height_display: float = Field(ge=0.95, le=1.8)
    line_height_body: float = Field(ge=1.2, le=1.9)
    alignment: Literal["left", "center", "right"]


class ColorDirection(BaseModel):
    palette_name: str
    background_hex: str
    surface_hex: str
    text_primary_hex: str
    text_secondary_hex: str
    accent_hex: str
    scrim_needed: bool = False
    polarity: Literal["dark", "light", "vibrant", "warm_neutral"]


class HierarchyPlan(BaseModel):
    primary_focal_point: Literal[
        "headline_typography", "subject_photo", "product_hero", "split_frame"
    ]
    composition_type: Literal[
        "swiss_editorial_grid",
        "full_bleed_atmospheric",
        "asymmetric_split_panel",
        "arched_portrait_frame",
        "polaroid_scrapbook",
        "letterbox_cinema",
    ]
    negative_space_target_pct: int = Field(ge=15, le=65)
    image_placement: Literal[
        "none",
        "full_bleed",
        "top_framed",
        "split_right",
        "split_left",
        "center_inset",
        "arched_center",
    ]
    visual_balance: Literal[
        "symmetric_calm", "asymmetric_tension", "bottom_anchored", "editorial_top_heavy"
    ]
    brand_positioning: str


class CopyContent(BaseModel):
    eyebrow: Optional[str] = None
    headline: str
    supporting_text: Optional[str] = None
    footer_badge: Optional[str] = None
    text_lock_verified: bool = True


class CreativeSpecification(BaseModel):
    """Structured senior graphic designer specification produced by Engine 02."""

    variation_index: Literal[1, 2, 3]
    variation_strategy: VariationStrategy
    design_rationale: str
    category: CreativeCategory
    output_format: FormatKey
    language: LanguageCode
    typography: TypographyDirection
    colors: ColorDirection
    hierarchy: HierarchyPlan
    copy: CopyContent
    face_preservation_required: bool = False


class IntelligenceAnalyzeRequest(BaseModel):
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
    has_user_photo: bool = False
    has_reference_design: bool = False
    preserve_face: bool = True


class IntelligenceAnalyzeResponse(BaseModel):
    brief: CreativeBrief
    variations: list[CreativeSpecification] = Field(min_length=3, max_length=3)
    requested_provider: Literal["rules", "ollama", "auto"]
    active_provider: Literal["rules", "ollama"]
