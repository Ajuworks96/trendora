from __future__ import annotations

import json
import logging

import httpx
from pydantic import ValidationError

from app.engines.intent.text_lock import verify_locked_segments_in_texts
from app.schemas.creative import CreativeBrief, IntelligenceAnalyzeRequest

logger = logging.getLogger("trendora.intent.ollama")

SYSTEM_PROMPT = """You are TRENDORA AI's creative brief analyzer.
Respond ONLY with valid JSON matching the exact schema requested.
CRITICAL RULE: Never translate, rewrite, correct, or remove any text listed in locked_segments.
Supported categories: cinematic, minimal_luxury, editorial, retro_film, magazine_cover, scrapbook, modern_typography, malayalam_quotes, romantic, birthday, travel, fashion, product_advertising, personal_branding, business_promotion, nostalgia.
Supported formats: instagram_story, instagram_portrait, instagram_square, whatsapp_status, reel_cover, landscape."""


def enrich_brief_with_ollama(
    req: IntelligenceAnalyzeRequest,
    baseline_brief: CreativeBrief,
    base_url: str,
    model: str,
    timeout_seconds: int = 15,
) -> CreativeBrief:
    """Optionally enrich CreativeBrief via local Ollama while strictly preserving Text-Lock invariants."""
    if baseline_brief.safety_blocked:
        return baseline_brief

    prompt_payload = {
        "user_prompt": req.prompt,
        "detected_language": baseline_brief.language,
        "locked_segments": baseline_brief.text_lock.locked_segments,
        "baseline_category": baseline_brief.category,
        "baseline_format": baseline_brief.output_format,
        "baseline_tone": baseline_brief.emotional_tone,
        "instructions": (
            "Return JSON with keys: category, emotional_tone, output_format, "
            "color_preferences (list of strings), extracted_copy (dict with optional eyebrow, headline, supporting_text, footer_badge)."
        ),
    }

    resp = httpx.post(
        f"{base_url.rstrip('/')}/api/generate",
        json={
            "model": model,
            "system": SYSTEM_PROMPT,
            "prompt": json.dumps(prompt_payload, ensure_ascii=False),
            "format": "json",
            "stream": False,
            "options": {"temperature": 0.2},
        },
        timeout=timeout_seconds,
    )
    resp.raise_for_status()
    raw_body = resp.json()
    parsed = json.loads(raw_body.get("response", "{}"))

    # Merge strictly validated overrides onto deterministic baseline
    extracted_copy = parsed.get("extracted_copy") or baseline_brief.extracted_copy
    if not isinstance(extracted_copy, dict):
        extracted_copy = baseline_brief.extracted_copy

    clean_copy = {
        str(k): str(v)
        for k, v in extracted_copy.items()
        if k in {"eyebrow", "headline", "supporting_text", "footer_badge"} and isinstance(v, str)
    }

    # Text-Lock Guard: if LLM altered or dropped any locked segment, reject copy override
    if baseline_brief.text_lock.enabled:
        if not verify_locked_segments_in_texts(
            baseline_brief.text_lock.locked_segments,
            list(clean_copy.values()),
        ):
            logger.warning("Ollama response failed Text-Lock invariant; preserving deterministic locked copy.")
            clean_copy = baseline_brief.extracted_copy

    merged = baseline_brief.model_copy(
        update={
            "category": parsed.get("category", baseline_brief.category),
            "emotional_tone": parsed.get("emotional_tone", baseline_brief.emotional_tone),
            "output_format": (
                parsed.get("output_format", baseline_brief.output_format)
                if req.format_key == "auto"
                else baseline_brief.output_format
            ),
            "color_preferences": parsed.get("color_preferences", baseline_brief.color_preferences)
            or baseline_brief.color_preferences,
            "extracted_copy": clean_copy,
            "intelligence_provider": "ollama",
        }
    )

    try:
        return CreativeBrief.model_validate(merged.model_dump())
    except ValidationError as exc:
        logger.warning("Ollama schema validation failed (%s); falling back to rules.", exc)
        return baseline_brief
