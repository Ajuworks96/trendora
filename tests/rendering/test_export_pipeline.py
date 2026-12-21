from __future__ import annotations

import json
import os
import sys
import time
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
WORKER_ROOT = REPO_ROOT / "apps" / "worker"
for p in (str(API_ROOT), str(WORKER_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.core.config import get_settings  # noqa: E402
from app.engines.export.renderer import render_inspect_and_export, shutdown_render_manager  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.document import TextLayer  # noqa: E402
from app.services.storage import LocalStorageProvider  # noqa: E402
from worker.cleanup import run_retention_cleanup  # noqa: E402


def _make_portrait_jpg(width: int = 900, height: int = 1200) -> bytes:
    img = Image.new("RGB", (width, height), (218, 178, 148))
    for y in range(height // 5, (3 * height) // 5):
        for x in range(width // 4, (3 * width) // 4):
            img.putpixel((x, y), (46, 62, 128))
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


def test_playwright_png_and_jpeg_export_with_malayalam_text_lock() -> None:
    client = TestClient(app)
    locked_ml = "പ്രതീക്ഷയുടെ പുതിയ പുലരി"
    compose_res = client.post(
        "/api/v1/creatives/compose",
        json={
            "prompt": f'Create a Malayalam Instagram story for "{locked_ml}" +91 98470 12345 ₹2,450',
            "format_key": "instagram_story",
        },
    )
    assert compose_res.status_code == 200
    doc = compose_res.json()["documents"][0]

    # 1. Lossless PNG Export (1080x1920)
    png_res = client.post(
        "/api/v1/creatives/export",
        json={"document": doc, "format": "png", "locked_segments": [locked_ml, "+91 98470 12345", "₹2,450"]},
    )
    assert png_res.status_code == 200, png_res.text
    png_meta = png_res.json()
    assert png_meta["width"] == 1080
    assert png_meta["height"] == 1920
    assert png_meta["validation_results"]["stage"] == "quality_inspector_m4"
    assert png_meta["validation_results"]["passed"] is True, png_meta["validation_results"]
    checks = png_meta["validation_results"]["checks"]
    assert checks["resolution_exact"] is True
    assert checks["fonts_loaded"] is True
    assert checks["no_text_overflow"] is True
    assert checks["text_lock_verified"] is True
    assert (checks["contrast_min_ratio"] or 0.0) >= 3.0

    dl_png = client.get(png_meta["download_url"])
    assert dl_png.status_code == 200
    assert "attachment" in dl_png.headers["content-disposition"]
    with Image.open(BytesIO(dl_png.content)) as im:
        assert im.format == "PNG"
        assert im.size == (1080, 1920)
        extrema = im.convert("RGB").getextrema()
        assert any(hi > lo for lo, hi in extrema), "Rendered PNG appears completely blank."

    # 2. Progressive JPEG Export on vector-compatible doc -> also test SVG conditional export
    import xml.etree.ElementTree as ET

    svg_res = client.post(
        "/api/v1/creatives/export",
        json={"document": doc, "format": "svg", "locked_segments": [locked_ml]},
    )
    assert svg_res.status_code == 200
    dl_svg = client.get(svg_res.json()["download_url"])
    assert dl_svg.status_code == 200
    assert b"<svg " in dl_svg.content
    svg_text_content = "".join(ET.fromstring(dl_svg.content).itertext())
    assert locked_ml in svg_text_content

    jpg_res = client.post(
        "/api/v1/creatives/export",
        json={"document": compose_res.json()["documents"][1], "format": "jpeg"},
    )
    assert jpg_res.status_code == 200
    dl_jpg = client.get(jpg_res.json()["download_url"])
    assert dl_jpg.status_code == 200
    with Image.open(BytesIO(dl_jpg.content)) as jim:
        assert jim.format == "JPEG"
        assert jim.size == (1080, 1920)


def test_photo_composited_export_and_conditional_svg_rejection() -> None:
    client = TestClient(app)
    up = client.post(
        "/api/v1/assets/upload",
        files={"file": ("subject.jpg", _make_portrait_jpg(), "image/jpeg")},
        data={"asset_type": "user_photo"},
    )
    assert up.status_code == 200
    photo_id = up.json()["asset_id"]

    try:
        comp = client.post(
            "/api/v1/creatives/compose",
            json={
                "prompt": 'Create a birthday portrait post "കൺമണി" without changing my face',
                "format_key": "instagram_portrait",
                "photo_asset_id": photo_id,
                "has_user_photo": True,
                "preserve_face": True,
            },
        )
        assert comp.status_code == 200
        # Variation 2 -> Arched Portrait Frame with uploaded photo
        doc = comp.json()["documents"][1]
        assert doc["export_capabilities"]["svg"] is False

        # SVG must be rejected with 422 when raster photos are present
        bad_svg = client.post("/api/v1/creatives/export", json={"document": doc, "format": "svg"})
        assert bad_svg.status_code == 422

        # Real 1080x1350 PNG export with local virtual asset route
        ok_png = client.post("/api/v1/creatives/export", json={"document": doc, "format": "png"})
        assert ok_png.status_code == 200, ok_png.text
        meta = ok_png.json()
        assert meta["width"] == 1080
        assert meta["height"] == 1350
        assert meta["validation_results"]["passed"] is True, meta["validation_results"]
        assert meta["validation_results"]["checks"]["required_content_present"] is True
        assert meta["validation_results"]["checks"]["face_avoidance_verified"] is True
    finally:
        client.delete(f"/api/v1/assets/{photo_id}")


def test_bounded_regeneration_repairs_low_contrast_and_overflow() -> None:
    client = TestClient(app)
    comp = client.post(
        "/api/v1/creatives/compose",
        json={"prompt": "Create a minimal dark square post", "format_key": "instagram_square"},
    )
    assert comp.status_code == 200
    doc_raw = json.loads(json.dumps(comp.json()["documents"][0]))

    # Corrupt contrast on dark/light palette AND shrink height so Engine 06 catches & repairs cleanly
    bg_hex = doc_raw["canvas"]["background"]["colors"][0]
    for lyr in doc_raw["layers"]:
        if lyr["type"] == "text" and lyr["role"] == "headline":
            lyr["typography"]["color"] = bg_hex  # 1:1 contrast!
            lyr["typography"]["font_size_px"] = 180  # Forces overflow inside box!
            lyr["wrapped_lines"] = [lyr["text"]]

    from app.schemas.document import parse_creative_document

    broken_doc = parse_creative_document(doc_raw)
    settings = get_settings()
    storage = LocalStorageProvider(settings.storage_path)

    resp, png_bytes = render_inspect_and_export(
        doc=broken_doc,
        export_format="png",
        locked_segments=[],
        settings=settings,
        storage=storage,
    )
    assert len(png_bytes) > 1000
    assert resp.validation_results.attempts_used >= 2
    assert resp.validation_results.checks.no_text_overflow is True
    assert (resp.validation_results.checks.contrast_min_ratio or 0.0) >= 3.0
    repaired_headlines = [
        lyr for lyr in resp.repaired_document.layers if isinstance(lyr, TextLayer) and lyr.role == "headline"
    ]
    assert repaired_headlines and repaired_headlines[0].typography.font_size_px < 180


def test_retention_cleanup_prunes_expired_files(tmp_path: Path) -> None:
    settings = get_settings().model_copy(update={"storage_root": str(tmp_path), "asset_retention_hours": 1, "export_retention_hours": 1})
    storage = LocalStorageProvider(settings.storage_path)
    storage.ensure_directories()

    old_file = storage.uploads_dir / "expired.jpg"
    fresh_file = storage.uploads_dir / "fresh.jpg"
    old_file.write_bytes(b"old")
    fresh_file.write_bytes(b"fresh")

    stale_ts = time.time() - 7200
    os.utime(old_file, (stale_ts, stale_ts))

    summary = run_retention_cleanup(settings)
    assert summary.uploads_removed == 1
    assert not old_file.exists()
    assert fresh_file.exists()
    shutdown_render_manager()
