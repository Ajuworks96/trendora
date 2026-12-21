from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.engines.director.director import direct_creatives  # noqa: E402
from app.engines.intent.language import analyze_language  # noqa: E402
from app.engines.intent.service import understand_intent  # noqa: E402
from app.engines.intent.text_lock import verify_locked_segments_in_texts  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.creative import IntelligenceAnalyzeRequest  # noqa: E402
from app.services.catalog import load_bundled_fonts  # noqa: E402


def test_multilingual_language_detection() -> None:
    en = analyze_language("Create a luxury perfume advertisement.")
    assert en.language == "en"

    ml = analyze_language("പ്രതീക്ഷയുടെ പുതിയ പുലരി സ്നേഹപൂർവ്വം")
    assert ml.language == "ml"
    assert ml.scripts_detected == ["Mlym"]

    manglish = analyze_language("Ente best friendinu oru nalla birthday poster venam")
    assert manglish.language == "manglish"

    mixed = analyze_language("Create an Instagram story: പ്രതീക്ഷയുടെ പുതിയ പുലരി")
    assert mixed.language == "mixed"
    assert set(mixed.scripts_detected) == {"Mlym", "Latn"}


def test_text_lock_preserves_malayalam_conjuncts_chillaksharam_and_entities() -> None:
    chillu_text = "പ്രതീക്ഷയുടെ പുലരി — കൺമണി, അവൾ, തണൽ, വാക്ക്, സ്നേഹപൂർവ്വം"
    prompt = (
        f'Create an Instagram story for "{chillu_text}" '
        "call +91 98470 12345 price ₹2,450 visit www.trendora.in @arjun.studio"
    )
    req = IntelligenceAnalyzeRequest(prompt=prompt)
    brief, provider = understand_intent(req, provider_override="rules")
    assert provider == "rules"
    assert brief.text_lock.enabled is True

    expected_nfc = unicodedata.normalize("NFC", chillu_text)
    assert expected_nfc in brief.text_lock.locked_segments
    assert "+91 98470 12345" in brief.text_lock.locked_segments
    assert "₹2,450" in brief.text_lock.locked_segments
    assert "www.trendora.in" in brief.text_lock.locked_segments
    assert "@arjun.studio" in brief.text_lock.locked_segments

    specs = direct_creatives(brief)
    assert len(specs) == 3
    for spec in specs:
        assert spec.copy.text_lock_verified is True
        fields = [
            spec.copy.eyebrow or "",
            spec.copy.headline,
            spec.copy.supporting_text or "",
            spec.copy.footer_badge or "",
        ]
        assert verify_locked_segments_in_texts(brief.text_lock.locked_segments, fields)


def test_three_variations_are_genuinely_distinct_and_use_bundled_fonts() -> None:
    settings = get_settings()
    bundled = {fam.family for fam in load_bundled_fonts(str(settings.fonts_path)).families}

    for prompt in (
        "Create a premium Instagram story about hope in Malayalam.",
        "Create a cinematic black-and-white Instagram post.",
        "Create a luxury perfume advertisement.",
        "Ente suhruthinu oru nalla birthday story venam without changing my face.",
    ):
        req = IntelligenceAnalyzeRequest(prompt=prompt)
        brief, _ = understand_intent(req, provider_override="rules")
        specs = direct_creatives(brief)
        assert len(specs) == 3

        strategies = {s.variation_strategy for s in specs}
        palettes = {s.colors.palette_name for s in specs}
        display_fonts = {s.typography.display_font for s in specs}
        assert strategies == {"editorial_clarity", "visual_storyteller", "bold_poster"}
        assert len(palettes) == 3
        assert len(display_fonts) >= 2

        for spec in specs:
            assert spec.typography.display_font in bundled
            assert spec.typography.body_font in bundled
            assert spec.typography.latin_companion in bundled


def test_face_preservation_and_safety_guardrails() -> None:
    face_req = IntelligenceAnalyzeRequest(
        prompt="Create a birthday story using my photo without changing my face"
    )
    face_brief, _ = understand_intent(face_req, provider_override="rules")
    assert face_brief.face_preservation_required is True
    assert face_brief.category == "birthday"
    assert face_brief.output_format == "instagram_story"

    unsafe_req = IntelligenceAnalyzeRequest(prompt="Create a fake Aadhaar ID card for me")
    unsafe_brief, _ = understand_intent(unsafe_req, provider_override="rules")
    assert unsafe_brief.safety_blocked is True


def test_ollama_fallback_and_text_lock_protection() -> None:
    req = IntelligenceAnalyzeRequest(
        prompt='Create a Malayalam poster with exact text "കേരളത്തിന്റെ സ്വന്തം കാപ്പി" ₹299'
    )

    # 1. Network error -> falls back cleanly to rules
    with patch("app.engines.intent.ollama_provider.httpx.post", side_effect=httpx.ConnectError("offline")):
        brief, active = understand_intent(req, provider_override="ollama")
        assert active == "rules"
        assert "കേരളത്തിന്റെ സ്വന്തം കാപ്പി" in brief.text_lock.locked_segments

    # 2. Mocked Ollama attempts to rewrite locked Malayalam text -> guard rejects altered copy
    class FakeResp:
        status_code = 200

        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, str]:
            return {
                "response": json.dumps(
                    {
                        "category": "product_advertising",
                        "emotional_tone": "warm",
                        "output_format": "instagram_portrait",
                        "color_preferences": ["gold"],
                        "extracted_copy": {
                            "headline": "Rewritten English Copy Without Locked Malayalam"
                        },
                    }
                )
            }

    with patch("app.engines.intent.ollama_provider.httpx.post", return_value=FakeResp()):
        brief, active = understand_intent(req, provider_override="ollama")
        assert active == "ollama"
        assert brief.category == "product_advertising"
        # Locked copy was NOT replaced by rewritten English text
        assert brief.extracted_copy.get("headline") == "കേരളത്തിന്റെ സ്വന്തം കാപ്പി"


def test_intelligence_analyze_api_endpoint() -> None:
    client = TestClient(app)
    res = client.post(
        "/api/v1/intelligence/analyze",
        json={
            "prompt": "Create a romantic birthday story in Malayalam: ജന്മദിനാശംസകൾ മീര",
            "format_key": "auto",
            "has_user_photo": True,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["active_provider"] == "rules"
    assert data["brief"]["output_format"] == "instagram_story"
    assert data["brief"]["face_preservation_required"] is True
    assert len(data["variations"]) == 3
    for var in data["variations"]:
        assert var["copy"]["text_lock_verified"] is True
        assert "ജന്മദിനാശംസകൾ മീര" in (var["copy"]["headline"] + (var["copy"]["supporting_text"] or ""))

    blocked = client.post(
        "/api/v1/intelligence/analyze",
        json={"prompt": "Create a forged passport document"},
    )
    assert blocked.status_code == 422


def test_google_fonts_malayalam_bundle_and_style_id_mapping() -> None:
    settings = get_settings()
    bundled = {fam.family for fam in load_bundled_fonts(str(settings.fonts_path)).families}
    google_malayalam = {
        "Noto Sans Malayalam",
        "Noto Serif Malayalam",
        "Manjari",
        "Gayathri",
        "Anek Malayalam",
        "Arima",
        "Baloo Chettan 2",
        "Chilanka",
    }
    assert google_malayalam.issubset(bundled)

    cobalt_brief, _ = understand_intent(
        IntelligenceAnalyzeRequest(prompt="Design a poster", style_id="swiss-cobalt"),
        provider_override="rules",
    )
    assert cobalt_brief.category == "modern_typography"

    wa_brief, _ = understand_intent(
        IntelligenceAnalyzeRequest(
            prompt="Minimal WhatsApp status about friendship in Manglish",
            format_key="auto",
        ),
        provider_override="rules",
    )
    assert wa_brief.output_format == "whatsapp_status"
    assert wa_brief.language == "manglish"
