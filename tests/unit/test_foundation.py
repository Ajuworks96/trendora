from __future__ import annotations

import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.main import app  # noqa: E402
from app.services.catalog import load_bundled_fonts, load_output_formats  # noqa: E402
from app.services.storage import LocalStorageProvider  # noqa: E402


def test_all_six_output_formats_loaded() -> None:
    settings = get_settings()
    catalog = load_output_formats(str(settings.schemas_path))
    keys = {fmt.key for fmt in catalog.formats}
    assert keys == {
        "instagram_story",
        "instagram_portrait",
        "instagram_square",
        "whatsapp_status",
        "reel_cover",
        "landscape",
    }
    reel = next(fmt for fmt in catalog.formats if fmt.key == "reel_cover")
    assert reel.width == 1080 and reel.height == 1920
    assert reel.safe_area.grid_crop_box is not None
    assert reel.safe_area.grid_crop_box.width == 1080
    assert reel.safe_area.grid_crop_box.height == 1080


def test_all_nineteen_sil_ofl_fonts_verified() -> None:
    settings = get_settings()
    fonts = load_bundled_fonts(str(settings.fonts_path))
    assert fonts.license_standard == "SIL Open Font License 1.1"
    assert len(fonts.families) == 19
    for fam in fonts.families:
        assert fam.license_verified is True, f"Font license or binary missing: {fam.family}"
        assert len(fam.files) >= 1


def test_storage_path_traversal_blocked(tmp_path: Path) -> None:
    provider = LocalStorageProvider(tmp_path)
    assert provider.check_writable() is True
    safe_file = provider.resolve_safe_path("uploads/test.png")
    assert safe_file.is_relative_to(tmp_path.resolve())

    try:
        provider.resolve_safe_path("../../etc/passwd")
    except ValueError:
        return
    raise AssertionError("Expected ValueError on path traversal")


def test_creative_document_schema_json_valid() -> None:
    schema_path = REPO_ROOT / "packages" / "schemas" / "creative_document.v1.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    assert schema["properties"]["schema_version"]["const"] == "1.0.0"
    assert "text" in schema["properties"]["layers"]["items"]["properties"]["type"]["enum"]


def test_capabilities_and_formats_endpoints() -> None:
    client = TestClient(app)
    res_formats = client.get("/api/v1/formats")
    assert res_formats.status_code == 200
    assert len(res_formats.json()["formats"]) == 6

    res_fonts = client.get("/api/v1/fonts")
    assert res_fonts.status_code == 200
    assert len(res_fonts.json()["families"]) == 19

    res_caps = client.get("/api/v1/capabilities")
    assert res_caps.status_code == 200
    caps = res_caps.json()
    assert caps["image_generation_mode"] == "disabled"
    assert caps["llm_active_mode"] in ("rules", "ollama")
    assert caps["bundled_fonts_count"] == 19
    assert len(caps["engines"]) == 7
    ready_ids = {e["id"] for e in caps["engines"] if e["status"] == "ready"}
    foundation_ids = {e["id"] for e in caps["engines"] if e["status"] == "foundation_only"}
    scheduled_ids = {e["id"] for e in caps["engines"] if e["status"] == "scheduled"}
    assert ready_ids == {"engine_01", "engine_02", "engine_03", "engine_04"}
    assert foundation_ids == {"engine_05"}
    assert scheduled_ids == {"engine_06", "engine_07"}
    assert res_caps.headers["x-content-type-options"] == "nosniff"
    assert res_caps.headers["x-frame-options"] == "DENY"
