from __future__ import annotations

import logging
from typing import Literal

import httpx

from app.core.config import get_settings
from app.engines.intent.ollama_provider import enrich_brief_with_ollama
from app.engines.intent.rules_provider import understand_prompt_rules
from app.schemas.creative import CreativeBrief, IntelligenceAnalyzeRequest
from app.services.ollama_probe import check_ollama_available

logger = logging.getLogger("trendora.intent")


def understand_intent(
    req: IntelligenceAnalyzeRequest,
    provider_override: Literal["rules", "ollama", "auto"] | None = None,
) -> tuple[CreativeBrief, Literal["rules", "ollama"]]:
    """Run Engine 01 with optional Ollama enrichment and guaranteed deterministic fallback."""
    settings = get_settings()
    provider = provider_override or settings.llm_provider

    # Always compute deterministic baseline first (<10ms, zero RAM)
    baseline = understand_prompt_rules(req)
    if baseline.safety_blocked or provider == "rules":
        return baseline, "rules"

    if provider == "auto" and not check_ollama_available(settings.ollama_base_url):
        return baseline, "rules"

    try:
        enriched = enrich_brief_with_ollama(
            req=req,
            baseline_brief=baseline,
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            timeout_seconds=settings.ollama_timeout_seconds,
        )
        return enriched, enriched.intelligence_provider
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        logger.warning("Ollama unavailable or failed (%s); using deterministic rules fallback.", exc)
        return baseline, "rules"
