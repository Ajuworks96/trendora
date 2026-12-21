from __future__ import annotations

import json
import sys
import unicodedata
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.engines.composition.providers import DisabledImageGenProvider  # noqa: E402
from app.engines.typography.shaping import split_grapheme_clusters, wrap_text_grapheme_safe  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.document import parse_creative_document  # noqa: E402
from app.services.catalog import load_curated_styles  # noqa: E402


def _make_sample_jpeg(width: int = 900, height: int = 1200, color: tuple[int, int, int] = (210, 145, 98)) -> bytes:
    img = Image.new("RGB", (width, height), color)
    # Paint contrasting center region so edge energy & palette diversity exist cleanly
    for y in range(height // 4, (3 * height) // 4):
        for x in range(width // 4, (3 * width) // 4):
            img.putpixel((x, y), (32, 54, 140))
    buf = BytesIO()
    exif = Image.Exif()
    exif[0x010F] = "SyntheticCamera"
    img.save(buf, format="JPEG", quality=90, exif=exif)
    return buf.getvalue()


def test_all_sixteen_curated_styles_loaded() -> None:
    settings = get_settings()
    styles_resp = load_curated_styles(str(settings.styles_path))
    categories = {s.category for s in styles_resp.styles}
    assert len(styles_resp.styles) == 16
    assert categories == {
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
    }

    client = TestClient(app)
    res = client.get("/api/v1/styles")
    assert res.status_code == 200
    assert len(res.json()["styles"]) == 16

    one = client.get("/api/v1/styles/malayalam_quotes")
    assert one.status_code == 200
    assert one.json()["category"] == "malayalam_quotes"

    missing = client.get("/api/v1/styles/does_not_exist")
    assert missing.status_code == 404


def test_malayalam_grapheme_clusters_and_wrapping_preserve_conjuncts() -> None:
    chillu_phrase = "സ്നേഹപൂർവ്വം പ്രതീക്ഷയുടെ കൺമണി അവൾ വാക്ക് ങ്ങ ന്റ"
    clusters = split_grapheme_clusters(chillu_phrase)
    rejoined = "".join(clusters)
    assert rejoined == unicodedata.normalize("NFC", chillu_phrase)

    # Standard word wrap keeps whole words exact
    wrapped_words = wrap_text_grapheme_safe(
        chillu_phrase,
        max_width_px=300.0,
        measure_fn=lambda s: float(len(s) * 18),
    )
    assert len(wrapped_words) >= 2
    assert " ".join(line.strip() for line in wrapped_words) == rejoined

    # Even forced mid-word narrow wrap never detaches vowel signs, Virama, or ZWJ
    forced_narrow = wrap_text_grapheme_safe(
        "സ്നേഹപൂർവ്വം",
        max_width_px=75.0,
        measure_fn=lambda s: float(len(s) * 18),
    )
    assert len(forced_narrow) >= 2
    for piece in forced_narrow:
        assert piece
        assert unicodedata.category(piece[0]) not in ("Mn", "Mc", "Cf")
        assert piece[0] not in ("\u0D4D", "\u200D", "\u200C")
    assert "".join(forced_narrow) == unicodedata.normalize("NFC", "സ്നേഹപൂർവ്വം")


def test_asset_upload_security_exif_strip_grading_and_delete() -> None:
    client = TestClient(app)

    # Reject SVG/script payload pretending to be JPEG
    bad_upload = client.post(
        "/api/v1/assets/upload",
        files={"file": ("evil.jpg", b'<svg onload="alert(1)"><script>x</script></svg>', "image/jpeg")},
        data={"asset_type": "user_photo"},
    )
    assert bad_upload.status_code == 415

    # Reject empty payload
    empty_upload = client.post(
        "/api/v1/assets/upload",
        files={"file": ("empty.jpg", b"", "image/jpeg")},
        data={"asset_type": "user_photo"},
    )
    assert empty_upload.status_code == 400

    # Valid JPEG upload -> EXIF stripped, dimensions saved, optical crop served cleanly
    raw_jpg = _make_sample_jpeg(900, 1200)
    ok_upload = client.post(
        "/api/v1/assets/upload",
        files={"file": ("portrait.jpg", raw_jpg, "image/jpeg")},
        data={"asset_type": "user_photo"},
    )
    assert ok_upload.status_code == 200
    asset = ok_upload.json()
    assert asset["width"] == 900
    assert asset["height"] == 1200
    assert asset["exif_stripped"] is True
    assert asset["consent_for_training"] is False
    assert asset["low_resolution_warning"] is False
    assert len(asset["face_boxes_normalized"]) == 1

    # Verify original served file has EXIF stripped
    orig_res = client.get(asset["preview_url"])
    assert orig_res.status_code == 200
    with Image.open(BytesIO(orig_res.content)) as saved_img:
        assert len(saved_img.getexif()) == 0

    # Verify optical graded + face-safe cropped variant
    graded_res = client.get(f"{asset['preview_url']}?preset=cinematic_noir&w=720&h=900")
    assert graded_res.status_code == 200
    with Image.open(BytesIO(graded_res.content)) as graded_img:
        assert graded_img.size == (720, 900)

    # Path traversal asset_id rejected
    traversal = client.get("/api/v1/assets/../../etc/passwd/file")
    assert traversal.status_code in (400, 404)

    # Privacy delete removes asset
    del_res = client.delete(f"/api/v1/assets/{asset['asset_id']}")
    assert del_res.status_code == 200
    assert client.get(asset["preview_url"]).status_code == 404


def test_compose_creatives_all_formats_photo_text_lock_and_make_it_mine() -> None:
    client = TestClient(app)
    photo_jpg = _make_sample_jpeg(1080, 1440, color=(235, 195, 165))
    ref_jpg = _make_sample_jpeg(800, 1000, color=(24, 34, 48))

    photo_res = client.post(
        "/api/v1/assets/upload",
        files={"file": ("me.jpg", photo_jpg, "image/jpeg")},
        data={"asset_type": "user_photo"},
    )
    ref_res = client.post(
        "/api/v1/assets/upload",
        files={"file": ("ref.jpg", ref_jpg, "image/jpeg")},
        data={"asset_type": "reference_design"},
    )
    assert photo_res.status_code == 200
    assert ref_res.status_code == 200
    photo_id = photo_res.json()["asset_id"]
    ref_id = ref_res.json()["asset_id"]

    ref_analysis = ref_res.json()["reference_analysis"]
    assert ref_analysis is not None
    assert ref_analysis["provider"] == "heuristic_cv"
    assert len(ref_analysis["extracted_palette_hex"]) >= 3

    try:
        locked_phrase = "ജന്മദിനാശംസകൾ കൺമണി"
        for fmt in (
            "instagram_story",
            "instagram_portrait",
            "instagram_square",
            "whatsapp_status",
            "reel_cover",
            "landscape",
        ):
            res = client.post(
                "/api/v1/creatives/compose",
                json={
                    "prompt": f'Create a birthday poster for "{locked_phrase}" without changing my face',
                    "format_key": fmt,
                    "photo_asset_id": photo_id,
                    "reference_asset_id": ref_id,
                    "has_user_photo": True,
                    "has_reference_design": True,
                    "preserve_face": True,
                },
            )
            assert res.status_code == 200, res.text
            body = res.json()
            assert body["reference_analysis"]["provider"] == "heuristic_cv"
            docs = body["documents"]
            assert len(docs) == 3

            families = {d["style_config"]["composition_family"] for d in docs}
            assert len(families) >= 2

            for doc in docs:
                parsed = parse_creative_document(doc)
                assert parsed.schema_version == "1.0.0"
                assert parsed.validation_results.passed is True, (
                    f"Format {fmt} v{parsed.variation_index} failed: {parsed.validation_results.warnings}"
                )
                assert parsed.validation_results.checks.text_lock_verified is True
                assert parsed.validation_results.checks.face_avoidance_verified is True
                assert parsed.validation_results.checks.reel_grid_crop_verified is True
                assert parsed.validation_results.checks.fonts_verified is True
                assert parsed.export_capabilities.png is True
                assert parsed.export_capabilities.jpeg is True

                text_layers = [lyr for lyr in parsed.layers if lyr.type == "text"]
                assert any(locked_phrase in lyr.text for lyr in text_layers)
                for lyr in text_layers:
                    if any(0x0D00 <= ord(ch) <= 0x0D7F for ch in lyr.text):
                        assert lyr.typography.letter_spacing_em == 0.0
    finally:
        client.delete(f"/api/v1/assets/{photo_id}")
        client.delete(f"/api/v1/assets/{ref_id}")


def test_validate_document_endpoint_and_disabled_image_gen_provider() -> None:
    stub = DisabledImageGenProvider()
    assert stub.is_available() is False
    assert stub.provider_name() == "disabled"
    assert stub.generate_backdrop(prompt="perfume", width=1080, height=1080) is None

    schema_path = REPO_ROOT / "packages" / "schemas" / "creative_document.v1.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    assert schema["properties"]["schema_version"]["const"] == "1.0.0"

    client = TestClient(app)
    res = client.post(
        "/api/v1/creatives/compose",
        json={"prompt": "Create a luxury perfume advertisement ₹2,450"},
    )
    assert res.status_code == 200
    doc = res.json()["documents"][0]

    # Tamper layer outside safe margin and verify validation catches it
    tampered = json.loads(json.dumps(doc))
    for lyr in tampered["layers"]:
        if lyr["type"] == "text":
            lyr["position"]["y"] = 1880.0
            break

    val_res = client.post("/api/v1/creatives/validate-document", json=tampered)
    assert val_res.status_code == 200
    assert val_res.json()["passed"] is False
    assert val_res.json()["checks"]["safe_area_compliant"] is False
