from __future__ import annotations

import sys
import unicodedata
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.core.rate_limit import reset_rate_limits  # noqa: E402
from app.engines.export.html_serializer import serialize_document_to_html  # noqa: E402
from app.engines.export.renderer import _RENDER_MANAGER  # noqa: E402
from app.engines.inspector.checks import inspect_rendered_output  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.document import (  # noqa: E402
    CanvasBackground,
    CanvasSpec,
    CreativeDocument,
    DimensionsPx,
    DocumentLanguage,
    DocumentSafeArea,
    DocumentStyleConfig,
    FontPairingConfig,
    PositionPx,
    StylePaletteConfig,
    TextLayer,
    TextLayerTypography,
)
from app.services.catalog import load_bundled_fonts  # noqa: E402
from app.services.storage import LocalStorageProvider  # noqa: E402


def test_every_single_bundled_font_loads_and_shapes_in_chromium() -> None:
    settings = get_settings()
    storage = LocalStorageProvider(settings.storage_path)
    fonts = load_bundled_fonts(str(settings.fonts_path))
    assert len(fonts.families) == 19

    malayalam_sample = "പ്രതീക്ഷയുടെ പുലരി — കൺമണി, അവൾ, തണൽ, വാക്ക്, സ്നേഹപൂർവ്വം"
    latin_sample = "Think it. Create it. Post it. 2026"

    for fam in fonts.families:
        is_ml = "ml" in fam.scripts
        text = malayalam_sample if is_ml else latin_sample
        doc = CreativeDocument(
            schema_version="1.0.0",
            document_id=f"doc_font_{fam.slug}",
            request_id="req_font_audit",
            variation_index=1,
            variation_strategy="editorial_clarity",
            canvas=CanvasSpec(
                format_key="instagram_square",
                width=1080,
                height=1080,
                background=CanvasBackground(type="solid", colors=["#FAFAF7"]),
                safe_area=DocumentSafeArea(top=68, right=68, bottom=68, left=68),
            ),
            design_category="malayalam_quotes" if is_ml else "editorial",
            language=DocumentLanguage(primary="ml" if is_ml else "en", scripts_detected=["Mlym"] if is_ml else ["Latn"]),
            style_config=DocumentStyleConfig(
                style_id="font_audit",
                composition_family="swiss_editorial_grid",
                palette=StylePaletteConfig(
                    primary_bg="#FAFAF7",
                    surface="#F2EFE9",
                    text_primary="#171717",
                    text_secondary="#5C5852",
                    accent="#3455DB",
                ),
                font_pairing=FontPairingConfig(display=fam.family, body=fam.family, latin_fallback="Inter"),
            ),
            layers=[
                TextLayer(
                    layer_id=f"lyr_headline_{fam.slug}",
                    z_index=1,
                    role="headline",
                    text=text,
                    position=PositionPx(x=72.0, y=280.0),
                    dimensions=DimensionsPx(width=936.0, height=480.0),
                    typography=TextLayerTypography(
                        font_family=fam.family,
                        fallback_families=["Noto Sans Malayalam", "Inter"],
                        font_size_px=54,
                        font_weight=400 if fam.slug in ("chilanka", "meera", "dyuthi", "karumbi", "uroob", "anjali-old-lipi") else 700,
                        line_height=1.5 if is_ml else 1.2,
                        letter_spacing_em=0.0,
                        color="#171717",
                        text_align="center",
                    ),
                )
            ],
        )
        html_doc = serialize_document_to_html(doc, settings=settings)
        png_bytes, dom = _RENDER_MANAGER.render_once(
            html_doc=html_doc, width=1080, height=1080, settings=settings, storage=storage
        )
        outcome = inspect_rendered_output(
            doc=doc,
            png_bytes=png_bytes,
            dom_metrics=dom,
            locked_segments=[unicodedata.normalize("NFC", text)],
        )
        assert outcome.validation.passed is True, f"Font {fam.family} failed audit: {outcome.validation.warnings}"
        assert outcome.validation.checks.fonts_loaded is True
        assert outcome.validation.checks.no_text_overflow is True
        assert outcome.validation.checks.text_lock_verified is True


def test_long_malayalam_and_mixed_copy_overflow_stress_across_formats() -> None:
    reset_rate_limits()
    client = TestClient(app)

    long_quote = (
        "ചില യാത്രകൾ നമ്മളെത്തന്നെ കണ്ടെത്താനുള്ളതാണ് — ഇരുണ്ട രാത്രികൾക്കപ്പുറം "
        "വെളിച്ചത്തിന്റെ മനോഹരമായ പ്രഭാതം കാത്തിരിക്കുന്നു"
    )
    prompt = f'Create a design for "{long_quote}" call +91 98470 12345 @trendora.ai ₹1,999'

    try:
        for fmt in ("instagram_story", "instagram_square", "reel_cover", "landscape"):
            comp = client.post("/api/v1/creatives/compose", json={"prompt": prompt, "format_key": fmt})
            assert comp.status_code == 200, comp.text
            for doc in comp.json()["documents"]:
                exp = client.post(
                    "/api/v1/creatives/export",
                    json={
                        "document": doc,
                        "format": "png",
                        "locked_segments": [long_quote, "+91 98470 12345", "@trendora.ai", "₹1,999"],
                    },
                )
                assert exp.status_code == 200, exp.text
                res = exp.json()
                assert res["validation_results"]["passed"] is True, (
                    f"Stress test failed {fmt} v{doc['variation_index']}: {res['validation_results']['warnings']}"
                )
                assert res["validation_results"]["checks"]["no_text_overflow"] is True
                assert res["validation_results"]["checks"]["text_lock_verified"] is True
                assert res["validation_results"]["checks"]["safe_area_compliant"] is True
    finally:
        reset_rate_limits()
