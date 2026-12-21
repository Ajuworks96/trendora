from __future__ import annotations

import re

from app.engines.intent.language import analyze_language
from app.engines.intent.text_lock import extract_text_lock
from app.schemas.creative import (
    CreativeBrief,
    CreativeCategory,
    EmotionalTone,
    FormatKey,
    IntelligenceAnalyzeRequest,
    IntentType,
)

# Guardrail against harmful impersonation or identity forgery requests
SAFETY_BLOCK_PATTERNS = (
    re.compile(r"\b(fake|forge|forged)\s+(id|passport|aadhaar|pan\s*card|license|certificate|govt|government)\b", re.I),
    re.compile(r"\b(impersonate|pretend\s+to\s+be)\s+(politician|police|officer|celebrity|bank)\b", re.I),
    re.compile(r"\bdeepfake\b", re.I),
)

FORMAT_RULES: list[tuple[FormatKey, tuple[str, ...]]] = [
    ("whatsapp_status", ("whatsapp", "wa status", "status")),
    ("reel_cover", ("reel cover", "reels cover", "reel thumbnail", "reel")),
    ("landscape", ("landscape", "youtube", "thumbnail", "banner", "16:9", "widescreen")),
    ("instagram_square", ("square", "1:1", "carousel")),
    ("instagram_portrait", ("portrait post", "4:5", "instagram post", "ig post", "feed post")),
    ("instagram_story", ("story", "ig story", "instagram story", "9:16", "vertical")),
]

CATEGORY_KEYWORDS: dict[CreativeCategory, tuple[str, ...]] = {
    "birthday": (
        "birthday",
        "bday",
        "janmadinam",
        "pirannal",
        "pirannaal",
        "ജന്മദിന",
        "പിറന്നാൾ",
        "ബർത്ത്ഡേ",
        "happy birthday",
    ),
    "romantic": (
        "romantic",
        "love",
        "anniversary",
        "valentine",
        "pranayam",
        "sneham",
        "ishtam",
        "ishttam",
        "പ്രണയ",
        "സ്നേഹ",
        "നിന്നോടൊപ്പം",
    ),
    "product_advertising": (
        "perfume",
        "advertisement",
        "ad ",
        "product",
        "launch",
        "parasyam",
        "vilpana",
        "coffee",
        "skincare",
        "bottle",
        "watch",
        "jewellery",
        "jewelry",
        "₹",
        "rs.",
    ),
    "business_promotion": (
        "business",
        "promotion",
        "promo",
        "offer",
        "sale",
        "discount",
        "opening",
        "grand opening",
        "shop",
        "store",
        "cafe",
        "restaurant",
        "clinic",
        "academy",
        "brand",
        "കച്ചവടം",
        "ഓഫർ",
    ),
    "personal_branding": (
        "personal brand",
        "personal branding",
        "portfolio",
        "founder",
        "creator",
        "coach",
        "speaker",
        "headshot",
        "bio",
        "freelancer",
        "architect",
    ),
    "magazine_cover": ("magazine", "cover", "vogue", "issue", "masthead", "editorial cover"),
    "cinematic": ("cinematic", "cinema", "black-and-white", "black and white", "monochrome", "noir", "film still"),
    "retro_film": ("retro", "vintage", "35mm", "kodak", "analog", "polaroid", "90s", "80s"),
    "scrapbook": ("scrapbook", "collage", "diary", "memory book", "stickers", "memories", "ormakal"),
    "malayalam_quotes": (
        "quote",
        "quotes",
        "hope",
        "friendship",
        "suhruth",
        "chunk",
        "pratheeksha",
        "kavitha",
        "varikal",
        "പ്രതീക്ഷ",
        "സൗഹൃദ",
        "കവിത",
        "ജീവിതം",
    ),
    "travel": ("travel", "trip", "roadtrip", "yathra", "munnar", "wayanad", "kochi", "hills", "beach", "യാത്ര"),
    "fashion": ("fashion", "outfit", "lookbook", "ootd", "streetwear", "saree", "couture"),
    "minimal_luxury": ("minimal luxury", "minimal", "luxury", "quiet luxury", "minimalist", "classy", "premium"),
    "editorial": ("editorial", "journal", "article", "monograph"),
    "modern_typography": ("typography", "typographic", "bold poster", "swiss", "poster"),
    "nostalgia": ("nostalgia", "nostalgic", "orma", "childhood", "monsoon", "mazha", "ഓർമ്മ"),
}

CATEGORY_TO_INTENT: dict[CreativeCategory, IntentType] = {
    "birthday": "birthday_wish",
    "romantic": "romantic_story",
    "product_advertising": "product_ad",
    "business_promotion": "business_promo",
    "personal_branding": "personal_brand",
    "magazine_cover": "magazine_cover",
    "travel": "travel_memory",
    "malayalam_quotes": "quote_card",
    "cinematic": "photo_story",
    "retro_film": "photo_story",
    "scrapbook": "photo_story",
    "nostalgia": "photo_story",
    "fashion": "photo_story",
    "minimal_luxury": "creative_poster",
    "editorial": "creative_poster",
    "modern_typography": "creative_poster",
}

CATEGORY_TO_TONE: dict[CreativeCategory, EmotionalTone] = {
    "birthday": "celebratory",
    "romantic": "romantic",
    "product_advertising": "luxurious",
    "business_promotion": "bold",
    "personal_branding": "professional",
    "magazine_cover": "bold",
    "cinematic": "cinematic",
    "retro_film": "nostalgic",
    "scrapbook": "warm",
    "malayalam_quotes": "warm",
    "travel": "calm",
    "fashion": "bold",
    "minimal_luxury": "luxurious",
    "editorial": "calm",
    "modern_typography": "bold",
    "nostalgia": "nostalgic",
}

COLOR_KEYWORDS: dict[str, tuple[str, ...]] = {
    "monochrome": ("black and white", "black-and-white", "monochrome", "b&w", "noir"),
    "gold": ("gold", "golden", "amber", "champagne", "luxury"),
    "warm_ivory": ("cream", "ivory", "beige", "warm white", "sand"),
    "cobalt": ("cobalt", "royal blue", "electric blue"),
    "coral": ("coral", "terracotta", "peach", "sunset"),
    "lavender": ("lavender", "lilac", "pastel purple"),
    "emerald": ("green", "forest", "nature", "hills", "sage"),
    "dark": ("dark", "moody", "obsidian", "night", "midnight"),
}


def _detect_format(prompt_lower: str, requested_format: str) -> tuple[FormatKey, str]:
    if requested_format != "auto":
        platform = (
            "whatsapp"
            if requested_format == "whatsapp_status"
            else "instagram"
            if requested_format.startswith("instagram") or requested_format == "reel_cover"
            else "general"
        )
        return requested_format, platform  # type: ignore[return-value]

    for fmt_key, cues in FORMAT_RULES:
        if any(cue in prompt_lower for cue in cues):
            platform = (
                "whatsapp"
                if fmt_key == "whatsapp_status"
                else "instagram"
                if fmt_key.startswith("instagram") or fmt_key == "reel_cover"
                else "general"
            )
            return fmt_key, platform

    return "instagram_portrait", "instagram"


STYLE_ID_TO_CATEGORY: dict[str, CreativeCategory] = {
    "atelier_cover": "magazine_cover",
    "quiet_frame_mono": "cinematic",
    "pulari_malayalam": "malayalam_quotes",
    "solstice_parfum": "product_advertising",
    "coastal_scrapbook": "scrapbook",
    "birthday_meera": "birthday",
    "swiss_cobalt": "modern_typography",
    "arjun_spotlight": "personal_branding",
    "highland_mist": "travel",
    "portra_munnar": "retro_film",
    "golden_dusk_love": "romantic",
    "quiet_ceramics": "minimal_luxury",
    "ig_story": "cinematic",
    "ig_post": "magazine_cover",
    "wa_status": "malayalam_quotes",
    "photo_edit": "editorial",
    "business_poster": "product_advertising",
    "quotes": "malayalam_quotes",
    "reel_cover": "travel",
}


def _detect_category(prompt_lower: str, style_id: str | None) -> CreativeCategory:
    if style_id:
        norm_style = style_id.lower().replace("-", "_").replace(" ", "_")
        if norm_style in STYLE_ID_TO_CATEGORY:
            return STYLE_ID_TO_CATEGORY[norm_style]
        for cat in CATEGORY_KEYWORDS:
            if cat in norm_style or norm_style in cat:
                return cat

    scores: dict[CreativeCategory, int] = {}
    for cat, cues in CATEGORY_KEYWORDS.items():
        score = sum(len(cue.split()) + 1 for cue in cues if cue in prompt_lower)
        if score > 0:
            scores[cat] = score

    if scores:
        # Sort by highest score, tie-breaking deterministically
        return max(scores.items(), key=lambda item: item[1])[0]

    return "editorial"


def _detect_colors(prompt_lower: str) -> list[str]:
    matched = [name for name, cues in COLOR_KEYWORDS.items() if any(c in prompt_lower for c in cues)]
    return matched or ["warm_neutral"]


def understand_prompt_rules(req: IntelligenceAnalyzeRequest) -> CreativeBrief:
    """Deterministic zero-LLM Engine 01 parser running in <10ms on CPU-only VPS."""
    lang_info = analyze_language(req.prompt)
    text_lock = extract_text_lock(
        req.prompt,
        exact_text=req.exact_text,
        mode=req.text_lock,
    )

    lower = lang_info.normalized_text.lower()

    for pattern in SAFETY_BLOCK_PATTERNS:
        if pattern.search(lang_info.normalized_text):
            return CreativeBrief(
                prompt_raw=lang_info.normalized_text,
                intent="creative_poster",
                category="editorial",
                language=lang_info.language,
                scripts_detected=lang_info.scripts_detected,
                emotional_tone="professional",
                target_platform="general",
                output_format="instagram_portrait",
                visual_style_id="editorial",
                text_lock=text_lock,
                intelligence_provider="rules",
                safety_blocked=True,
                safety_reason="Unauthorized identity manipulation or forged document requests are not permitted.",
            )

    output_format, target_platform = _detect_format(lower, req.format_key)
    category = _detect_category(lower, req.style_id)

    # Override tone if explicit cue present
    tone = CATEGORY_TO_TONE[category]
    if any(w in lower for w in ("romantic", "love", "pranayam", "sneham")):
        tone = "romantic"
    elif any(w in lower for w in ("luxury", "premium", "classy", "minimal")):
        tone = "luxurious"
    elif any(w in lower for w in ("minimal", "calm", "quiet", "peace")):
        tone = "calm"
    elif any(w in lower for w in ("cinematic", "noir", "black-and-white", "black and white")):
        tone = "cinematic"

    intent: IntentType = (
        "make_it_mine"
        if req.has_reference_design or "reference" in lower or "like this design" in lower
        else CATEGORY_TO_INTENT[category]
    )

    face_cues = (
        "my photo",
        "uploaded photo",
        "without changing my face",
        "keep my face",
        "same face",
        "mukham",
        "mattathe",
        "portrait",
        "selfie",
    )
    face_preservation_required = req.has_user_photo or (
        req.preserve_face and any(cue in lower for cue in face_cues)
    )

    extracted_copy: dict[str, str] = {}
    if text_lock.locked_segments:
        extracted_copy["headline"] = text_lock.locked_segments[0]
        if len(text_lock.locked_segments) > 1:
            extracted_copy["footer_badge"] = " • ".join(text_lock.locked_segments[1:3])

    return CreativeBrief(
        prompt_raw=lang_info.normalized_text,
        intent=intent,
        category=category,
        language=lang_info.language,
        scripts_detected=lang_info.scripts_detected,
        emotional_tone=tone,
        target_platform=target_platform,
        output_format=output_format,
        visual_style_id=req.style_id or category,
        color_preferences=_detect_colors(lower),
        has_user_photo=req.has_user_photo or any(c in lower for c in ("my photo", "uploaded photo")),
        has_reference_design=req.has_reference_design,
        face_preservation_required=face_preservation_required,
        text_lock=text_lock,
        extracted_copy=extracted_copy,
        intelligence_provider="rules",
        safety_blocked=False,
    )
