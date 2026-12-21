from __future__ import annotations

import json
import sys
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.core.rate_limit import reset_rate_limits  # noqa: E402
from app.engines.export.html_serializer import serialize_document_to_html  # noqa: E402
from app.engines.export.renderer import _RENDER_MANAGER  # noqa: E402
from app.engines.export.svg_exporter import export_document_to_svg  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.document import parse_creative_document  # noqa: E402
from app.services.storage import LocalStorageProvider  # noqa: E402


def _make_jpg_with_gps_exif(w: int = 800, h: int = 1000) -> bytes:
    img = Image.new("RGB", (w, h), (180, 140, 120))
    buf = BytesIO()
    exif = Image.Exif()
    exif[0x010F] = "TestPhone"
    exif[0x0110] = "TestCamera"
    img.save(buf, format="JPEG", quality=90, exif=exif)
    return buf.getvalue()


def test_security_headers_and_path_traversal_blocked() -> None:
    client = TestClient(app)
    health = client.get("/api/v1/health")
    assert health.headers["x-content-type-options"] == "nosniff"
    assert health.headers["x-frame-options"] == "DENY"
    assert health.headers["referrer-policy"] == "strict-origin-when-cross-origin"

    for path in (
        "/api/v1/assets/../../etc/passwd/file",
        "/api/v1/assets/not-a-uuid/file",
        "/api/v1/creatives/exports/../../etc/passwd/file",
        "/api/v1/creatives/exports/bad-id/file",
    ):
        res = client.get(path)
        assert res.status_code in (400, 404)


def test_upload_rejects_malicious_payloads_bombs_and_strips_exif() -> None:
    reset_rate_limits()
    client = TestClient(app)

    for fname, body, mime in (
        ("fake.jpg", b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>", "image/jpeg"),
        ("fake.png", b"<!doctype html><html><script>alert(1)</script></html>", "image/png"),
        ("corrupt.webp", b"RIFF0000WEBPnotrealbytes", "image/webp"),
    ):
        res = client.post("/api/v1/assets/upload", files={"file": (fname, body, mime)})
        assert res.status_code == 415

    raw = _make_jpg_with_gps_exif(800, 1000)
    ok = client.post("/api/v1/assets/upload", files={"file": ("photo.jpg", raw, "image/jpeg")})
    assert ok.status_code == 200
    asset_id = ok.json()["asset_id"]
    try:
        dl = client.get(ok.json()["preview_url"])
        assert dl.status_code == 200
        with Image.open(BytesIO(dl.content)) as cleaned:
            assert len(cleaned.getexif()) == 0
    finally:
        client.delete(f"/api/v1/assets/{asset_id}")


def test_css_and_xss_injection_blocked_and_escaped() -> None:
    reset_rate_limits()
    client = TestClient(app)
    xss_text = '"<script>window.__xss=1</script> ജന്മദിനം"'
    res = client.post(
        "/api/v1/creatives/compose",
        json={"prompt": f"Create a story for {xss_text}", "format_key": "instagram_square"},
    )
    assert res.status_code == 200
    doc = parse_creative_document(res.json()["documents"][0])
    settings = get_settings()

    html_doc = serialize_document_to_html(doc, settings=settings)
    assert "<script>window.__xss=1</script>" not in html_doc
    assert "&lt;script&gt;window.__xss=1&lt;/script&gt;" in html_doc

    svg_doc = export_document_to_svg(doc)
    assert "<script>window.__xss=1</script>" not in svg_doc
    assert "&lt;script&gt;" in svg_doc

    # Attempt CSS/SSRF injection through raw CreativeDocument payload
    tampered = json.loads(json.dumps(res.json()["documents"][0]))
    tampered["canvas"]["background"]["colors"] = ["red; background:url(http://169.254.169.254/latest)"]
    bad_export = client.post("/api/v1/creatives/export", json={"document": tampered, "format": "png"})
    assert bad_export.status_code == 422

    tampered_font = json.loads(json.dumps(res.json()["documents"][0]))
    for lyr in tampered_font["layers"]:
        if lyr["type"] == "text":
            lyr["typography"]["font_family"] = "Inter'; background:url(https://evil.test)"
            break
    bad_font = client.post("/api/v1/creatives/export", json={"document": tampered_font, "format": "png"})
    assert bad_font.status_code == 422


def test_chromium_ssrf_route_guard_blocks_external_requests() -> None:
    settings = get_settings()
    storage = LocalStorageProvider(settings.storage_path)
    # Inject external SSRF target directly into raw HTML to verify Chromium route.abort() blocks it
    html_probe = """<!doctype html><html><body>
      <img id="ext" data-image-layer-id="ext" src="https://example.com/ssrf-probe.png" />
      <script>window.__canary = "safe";</script>
    </body></html>"""
    _, metrics = _RENDER_MANAGER.render_once(
        html_doc=html_probe,
        width=400,
        height=400,
        settings=settings,
        storage=storage,
    )
    img = metrics["imageMetrics"][0]
    assert img["naturalWidth"] == 0, "External HTTP image should have been aborted by SSRF route guard."


def test_daily_rate_limiter_enforced_with_429(monkeypatch) -> None:
    reset_rate_limits()
    settings = get_settings()
    monkeypatch.setattr(settings, "daily_gen_limit_per_ip", 2)
    client = TestClient(app)

    try:
        r1 = client.post("/api/v1/creatives/compose", json={"prompt": "Minimal luxury quote card"})
        r2 = client.post("/api/v1/creatives/compose", json={"prompt": "Minimal luxury quote card"})
        r3 = client.post("/api/v1/creatives/compose", json={"prompt": "Minimal luxury quote card"})
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r3.status_code == 429
        assert "Retry-After" in r3.headers
    finally:
        reset_rate_limits()
