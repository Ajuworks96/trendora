from __future__ import annotations

import concurrent.futures
import json
import mimetypes
import uuid
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from typing import Any, Literal, Optional
from urllib.parse import unquote

from PIL import Image
from playwright.sync_api import Browser, Playwright, Route, sync_playwright

from app.core.config import Settings
from app.engines.composition.asset_ingest import AssetValidationError, resolve_composed_asset_path
from app.engines.export.html_serializer import VIRTUAL_ORIGIN, serialize_document_to_html
from app.engines.export.svg_exporter import SvgExportNotSupportedError, export_document_to_svg
from app.engines.inspector.checks import inspect_rendered_output
from app.engines.inspector.repair import propose_repaired_document
from app.schemas.document import CreativeDocument, ExportResponse, ImageLayer
from app.services.storage import LocalStorageProvider

_INSPECT_DOM_JS = """async () => {
  await document.fonts.ready;
  const canvas = document.getElementById('trendora-canvas');
  const fontsStatus = document.fonts.status;
  const loadedFamilies = Array.from(document.fonts)
    .filter((f) => f.status === 'loaded')
    .map((f) => f.family.replace(/^["']|["']$/g, ''));

  const textMetrics = Array.from(document.querySelectorAll('[data-layer-role]')).map((el) => {
    const r = el.getBoundingClientRect();
    return {
      layer_id: el.dataset.layerId || '',
      role: el.dataset.layerRole || '',
      font_family: el.dataset.fontFamily || '',
      text_color: el.dataset.textColor || '#171717',
      font_size: Number(el.dataset.fontSize || 16),
      font_weight: Number(el.dataset.fontWeight || 400),
      locked_nfc: el.dataset.lockedNfc || '',
      text_content: el.textContent || '',
      scrollWidth: el.scrollWidth,
      clientWidth: el.clientWidth,
      scrollHeight: el.scrollHeight,
      clientHeight: el.clientHeight,
      rect: { x: r.x, y: r.y, width: r.width, height: r.height },
    };
  });

  const imageMetrics = Array.from(document.querySelectorAll('img[data-image-layer-id]')).map((img) => ({
    layer_id: img.dataset.imageLayerId || '',
    complete: img.complete,
    naturalWidth: img.naturalWidth,
    naturalHeight: img.naturalHeight,
  }));

  return {
    canvasRect: canvas ? canvas.getBoundingClientRect().toJSON() : null,
    fontsStatus,
    loadedFamilies: Array.from(new Set(loadedFamilies)),
    textMetrics,
    imageMetrics,
  };
}"""


@lru_cache(maxsize=64)
def _read_font_bytes_cached(path_str: str) -> bytes:
    return Path(path_str).read_bytes()


def detect_chromium_executable(configured: Optional[str]) -> Optional[str]:
    candidates = [
        configured,
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
    ]
    for path_str in candidates:
        if path_str and Path(path_str).is_file():
            return path_str
    return None


class _ChromiumRenderManager:
    """Thread-affine warm Chromium executor preserving Playwright greenlet safety & bounded RAM."""

    def __init__(self) -> None:
        self._executor = concurrent.futures.ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="trendora-chromium"
        )
        self._pw: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._jobs_since_recycle = 0

    def _ensure_browser_on_thread(self, settings: Settings) -> Browser:
        if self._browser is not None and self._jobs_since_recycle >= settings.chromium_recycle_after_jobs:
            self._close_on_thread()

        if self._browser is None or not self._browser.is_connected():
            self._close_on_thread()
            self._pw = sync_playwright().start()
            exe_path = detect_chromium_executable(settings.chromium_executable_path)
            launch_kwargs: dict[str, Any] = {
                "headless": True,
                "args": [
                    "--no-sandbox",
                    "--disable-gpu",
                    "--disable-dev-shm-usage",
                    f"--js-flags=--max-old-space-size={min(512, settings.chromium_memory_limit_mb)}",
                ],
            }
            if exe_path:
                launch_kwargs["executable_path"] = exe_path
            self._browser = self._pw.chromium.launch(**launch_kwargs)
            self._jobs_since_recycle = 0

        self._jobs_since_recycle += 1
        return self._browser

    def _render_on_thread(
        self,
        *,
        html_doc: str,
        width: int,
        height: int,
        settings: Settings,
        storage: LocalStorageProvider,
    ) -> tuple[bytes, dict[str, Any]]:
        fonts_root = settings.fonts_path.resolve()
        browser = self._ensure_browser_on_thread(settings)
        ctx = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
        )

        def _route_guard(route: Route) -> None:
            url = route.request.url
            if url == f"{VIRTUAL_ORIGIN}/canvas.html":
                route.fulfill(
                    status=200,
                    content_type="text/html; charset=utf-8",
                    body=html_doc,
                )
                return

            if url.startswith(f"{VIRTUAL_ORIGIN}/fonts/"):
                rel_part = unquote(url[len(f"{VIRTUAL_ORIGIN}/fonts/") :]).lstrip("/")
                candidate = (fonts_root / rel_part).resolve()
                if candidate.is_relative_to(fonts_root) and candidate.is_file():
                    route.fulfill(
                        status=200,
                        content_type="font/ttf",
                        body=_read_font_bytes_cached(str(candidate)),
                    )
                    return
                route.abort()
                return

            if url.startswith(f"{VIRTUAL_ORIGIN}/assets/"):
                tail = url[len(f"{VIRTUAL_ORIGIN}/assets/") :].split("/")
                if len(tail) == 3:
                    asset_id = unquote(tail[0])
                    dims_str = tail[1]
                    preset = unquote(tail[2])
                    try:
                        w_str, h_str = dims_str.split("x", 1)
                        path, mime = resolve_composed_asset_path(
                            asset_id=asset_id,
                            storage=storage,
                            preset=preset,
                            w=int(w_str),
                            h=int(h_str),
                        )
                        route.fulfill(
                            status=200,
                            content_type=mime,
                            body=path.read_bytes(),
                        )
                        return
                    except (AssetValidationError, ValueError, OSError):
                        route.abort()
                        return
                route.abort()
                return

            # Block ALL external HTTP/HTTPS/WS/file traffic to enforce strict SSRF isolation
            route.abort()

        try:
            ctx.route("**/*", _route_guard)
            page = ctx.new_page()
            page.set_default_timeout(settings.job_timeout_seconds * 1000)
            page.goto(f"{VIRTUAL_ORIGIN}/canvas.html", wait_until="load")
            dom_metrics = page.evaluate(_INSPECT_DOM_JS)
            png_bytes = page.screenshot(type="png")
            return png_bytes, dom_metrics
        finally:
            ctx.close()

    def render_once(
        self,
        *,
        html_doc: str,
        width: int,
        height: int,
        settings: Settings,
        storage: LocalStorageProvider,
    ) -> tuple[bytes, dict[str, Any]]:
        """Render serialized HTML on dedicated Playwright greenlet thread."""
        fut = self._executor.submit(
            self._render_on_thread,
            html_doc=html_doc,
            width=width,
            height=height,
            settings=settings,
            storage=storage,
        )
        return fut.result(timeout=float(settings.job_timeout_seconds + 15))

    def _close_on_thread(self) -> None:
        try:
            if self._browser is not None:
                self._browser.close()
        except Exception:
            pass
        try:
            if self._pw is not None:
                self._pw.stop()
        except Exception:
            pass
        self._browser = None
        self._pw = None
        self._jobs_since_recycle = 0

    def shutdown(self) -> None:
        try:
            self._executor.submit(self._close_on_thread).result(timeout=10.0)
        except Exception:
            pass


_RENDER_MANAGER = _ChromiumRenderManager()


def shutdown_render_manager() -> None:
    _RENDER_MANAGER.shutdown()


def render_inspect_and_export(
    *,
    doc: CreativeDocument,
    export_format: Literal["png", "jpeg", "svg"],
    locked_segments: list[str],
    settings: Settings,
    storage: LocalStorageProvider,
) -> tuple[ExportResponse, bytes]:
    """Run bounded Engine 06 inspection + repair and Engine 07 Playwright/SVG export."""
    if export_format == "svg" and (
        not doc.export_capabilities.svg or any(isinstance(lyr, ImageLayer) for lyr in doc.layers)
    ):
        raise SvgExportNotSupportedError(
            doc.export_capabilities.svg_disabled_reason
            or "SVG export is only supported for vector-only compositions without raster photos."
        )

    max_attempts = 1 + max(0, settings.max_variation_retries)
    working_doc = doc
    last_png = b""
    last_outcome = None

    for attempt in range(1, max_attempts + 1):
        html_doc = serialize_document_to_html(working_doc, settings=settings)
        png_bytes, dom_metrics = _RENDER_MANAGER.render_once(
            html_doc=html_doc,
            width=working_doc.canvas.width,
            height=working_doc.canvas.height,
            settings=settings,
            storage=storage,
        )
        outcome = inspect_rendered_output(
            doc=working_doc,
            png_bytes=png_bytes,
            dom_metrics=dom_metrics,
            locked_segments=locked_segments,
            attempts_used=attempt,
        )
        last_png = png_bytes
        last_outcome = outcome
        working_doc = working_doc.model_copy(update={"validation_results": outcome.validation})
        if outcome.validation.passed:
            break
        if attempt < max_attempts:
            working_doc = propose_repaired_document(working_doc, outcome, settings)

    assert last_outcome is not None

    if export_format == "svg":
        svg_text = export_document_to_svg(working_doc)
        out_bytes = svg_text.encode("utf-8")
        ext = "svg"
        mime = "image/svg+xml"
    elif export_format == "jpeg":
        with Image.open(BytesIO(last_png)) as im:
            rgb = im.convert("RGB")
            buf = BytesIO()
            rgb.save(buf, format="JPEG", quality=92, progressive=True, optimize=True)
            out_bytes = buf.getvalue()
        ext = "jpg"
        mime = "image/jpeg"
    else:
        out_bytes = last_png
        ext = "png"
        mime = "image/png"

    export_id = str(uuid.uuid4())
    storage.ensure_directories()
    export_key = f"exports/{export_id}.{ext}"
    out_path = storage.resolve_safe_path(export_key)
    out_path.write_bytes(out_bytes)

    meta_path = storage.resolve_safe_path(f"exports/{export_id}.meta.json")
    meta_payload = {
        "export_id": export_id,
        "document_id": working_doc.document_id,
        "format": export_format,
        "mime_type": mime,
        "width": working_doc.canvas.width,
        "height": working_doc.canvas.height,
        "byte_size": len(out_bytes),
        "storage_key": export_key,
    }
    meta_path.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8")

    resp = ExportResponse(
        export_id=export_id,
        document_id=working_doc.document_id,
        format=export_format,
        mime_type=mime,
        width=working_doc.canvas.width,
        height=working_doc.canvas.height,
        byte_size=len(out_bytes),
        download_url=f"/api/v1/creatives/exports/{export_id}/file",
        preview_url=f"/api/v1/creatives/exports/{export_id}/file?inline=1",
        validation_results=last_outcome.validation,
        repaired_document=working_doc,
        persisted_to_db=False,
    )
    return resp, out_bytes


def resolve_export_file(export_id: str, storage: LocalStorageProvider) -> tuple[Path, str, str]:
    try:
        valid_id = str(uuid.UUID(export_id))
    except ValueError as exc:
        raise AssetValidationError("invalid_export_id", "Invalid export identifier.") from exc

    meta_path = storage.resolve_safe_path(f"exports/{valid_id}.meta.json")
    if not meta_path.is_file():
        raise AssetValidationError("export_not_found", "Requested export was not found or expired.", status_code=404)

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    file_path = storage.resolve_safe_path(meta["storage_key"])
    if not file_path.is_file():
        raise AssetValidationError("export_not_found", "Export artifact file missing.", status_code=404)

    mime = meta.get("mime_type") or mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
    return file_path, mime, file_path.name
