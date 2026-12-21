from __future__ import annotations

import statistics
import unicodedata
from dataclasses import dataclass
from io import BytesIO
from typing import Any

from PIL import Image

from app.engines.intent.text_lock import verify_locked_segments_in_texts
from app.engines.layout.constraints import Rect, map_face_boxes_to_canvas
from app.schemas.document import (
    CreativeDocument,
    DocumentValidationChecks,
    DocumentValidationResults,
    ImageLayer,
)


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6:
        return (23, 23, 23)
    try:
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    except ValueError:
        return (23, 23, 23)


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def wcag_contrast(rgb_a: tuple[int, int, int], rgb_b: tuple[int, int, int]) -> float:
    la = _relative_luminance(rgb_a)
    lb = _relative_luminance(rgb_b)
    lighter, darker = max(la, lb), min(la, lb)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def _sample_region_background_rgb(img: Image.Image, rect: dict[str, Any]) -> tuple[int, int, int]:
    x0 = max(0, min(img.width - 2, int(round(float(rect.get("x", 0))))))
    y0 = max(0, min(img.height - 2, int(round(float(rect.get("y", 0))))))
    rw = max(2, int(round(float(rect.get("width", 10)))))
    rh = max(2, int(round(float(rect.get("height", 10)))))
    x1 = min(img.width, x0 + rw)
    y1 = min(img.height, y0 + rh)

    crop = img.crop((x0, y0, x1, y1)).convert("RGB")
    if crop.width > 80 or crop.height > 80:
        crop.thumbnail((80, 80), Image.Resampling.BILINEAR)
    pixels = list(crop.getdata())
    if not pixels:
        return (250, 250, 247)
    r_med = int(statistics.median(p[0] for p in pixels))
    g_med = int(statistics.median(p[1] for p in pixels))
    b_med = int(statistics.median(p[2] for p in pixels))
    return (r_med, g_med, b_med)


@dataclass
class InspectionOutcome:
    validation: DocumentValidationResults
    overflow_layer_ids: list[str]
    low_contrast_layer_ids: list[str]
    out_of_bounds_layer_ids: list[str]
    overlapping_layer_ids: list[str]


def inspect_rendered_output(
    *,
    doc: CreativeDocument,
    png_bytes: bytes,
    dom_metrics: dict[str, Any],
    locked_segments: list[str],
    attempts_used: int = 1,
) -> InspectionOutcome:
    """Run all deterministic Engine 06 quality checks over Chromium DOM + rendered PNG pixels."""
    warnings: list[str] = []
    overflow_ids: list[str] = []
    low_contrast_ids: list[str] = []
    oob_ids: list[str] = []
    overlap_ids: list[str] = []

    with Image.open(BytesIO(png_bytes)) as rendered_img:
        rendered_w, rendered_h = rendered_img.size
        resolution_exact = rendered_w == doc.canvas.width and rendered_h == doc.canvas.height
        if not resolution_exact:
            warnings.append(
                f"Export dimensions {rendered_w}x{rendered_h} != expected {doc.canvas.width}x{doc.canvas.height}."
            )

        text_metrics: list[dict[str, Any]] = dom_metrics.get("textMetrics", [])
        image_metrics: list[dict[str, Any]] = dom_metrics.get("imageMetrics", [])
        fonts_status: str = str(dom_metrics.get("fontsStatus", ""))
        loaded_families = {str(f).lower() for f in dom_metrics.get("loadedFamilies", [])}

        # Check 7: Font loading
        requested_families = {
            str(tm.get("font_family", "")).lower()
            for tm in text_metrics
            if tm.get("font_family")
        }
        missing_fonts = [fam for fam in requested_families if fam not in loaded_families]
        fonts_loaded = fonts_status == "loaded" and len(missing_fonts) == 0
        if not fonts_loaded:
            warnings.append(f"Fonts not fully loaded in Chromium: {', '.join(missing_fonts) or fonts_status}.")

        # Check 2 & Check 9: Text-Lock & Required Content
        rendered_texts = [unicodedata.normalize("NFC", str(tm.get("text_content", ""))) for tm in text_metrics]
        all_locked: list[str] = list(locked_segments)
        for tm in text_metrics:
            seg = str(tm.get("locked_nfc", "")).strip()
            if seg and seg not in all_locked:
                all_locked.append(seg)

        text_lock_ok = verify_locked_segments_in_texts(all_locked, rendered_texts)
        if not text_lock_ok:
            warnings.append("One or more Text-Lock strings failed exact Unicode NFC preservation.")

        headline_present = any(
            tm.get("role") == "headline" and str(tm.get("text_content", "")).strip()
            for tm in text_metrics
        )
        all_images_loaded = all(
            bool(im.get("complete")) and int(im.get("naturalWidth", 0)) > 0
            for im in image_metrics
        )
        required_present = headline_present and all_images_loaded
        if not required_present:
            warnings.append("Required headline or uploaded photograph failed to render cleanly.")

        # Check 8: Non-blocking image resolution warning (> 1.8x upscale)
        for asset_ref in doc.assets:
            if asset_ref.role == "subject_photo":
                for lyr in doc.layers:
                    if isinstance(lyr, ImageLayer) and lyr.asset_id == asset_ref.asset_id:
                        scale_x = lyr.dimensions.width / max(1, asset_ref.original_width)
                        scale_y = lyr.dimensions.height / max(1, asset_ref.original_height)
                        if max(scale_x, scale_y) > 1.8:
                            warnings.append(
                                f"Uploaded image ({asset_ref.original_width}x{asset_ref.original_height}) upscaled > 1.8x."
                            )

        # Checks 3, 4, 5, 6: Overflow, Safe Area / Reel Grid, Overlaps, WCAG Pixel Contrast
        safe = doc.canvas.safe_area
        safe_rect = Rect(
            x=float(safe.left),
            y=float(safe.top),
            width=float(doc.canvas.width - safe.left - safe.right),
            height=float(doc.canvas.height - safe.top - safe.bottom),
        )
        grid_rect = (
            Rect(
                x=float(safe.grid_crop_box.x),
                y=float(safe.grid_crop_box.y),
                width=float(safe.grid_crop_box.width),
                height=float(safe.grid_crop_box.height),
            )
            if doc.canvas.format_key == "reel_cover" and safe.grid_crop_box is not None
            else None
        )

        # Protected face boxes in canvas px
        face_rects: list[Rect] = []
        image_layers = [lyr for lyr in doc.layers if isinstance(lyr, ImageLayer)]
        if image_layers:
            img0 = image_layers[0]
            img_rect = Rect(
                x=img0.position.x,
                y=img0.position.y,
                width=img0.dimensions.width,
                height=img0.dimensions.height,
            )
            for ref in doc.assets:
                if ref.preserve_face and ref.face_boxes_normalized:
                    face_rects.extend(
                        map_face_boxes_to_canvas(img_rect, ref.face_boxes_normalized, padding_ratio=0.15)
                    )

        measured_rects: list[tuple[str, str, Rect]] = []
        min_contrast_seen: float | None = None
        contrast_ok = True

        for tm in text_metrics:
            lyr_id = str(tm.get("layer_id", ""))
            role = str(tm.get("role", ""))
            sw = int(tm.get("scrollWidth", 0))
            cw = int(tm.get("clientWidth", 0))
            sh = int(tm.get("scrollHeight", 0))
            ch = int(tm.get("clientHeight", 0))
            if sh > ch + 4 or sw > cw + 4:
                overflow_ids.append(lyr_id)
                warnings.append(f"Overflow detected on {lyr_id}: scroll={sw}x{sh}, box={cw}x{ch}.")

            dom_r = tm.get("rect", {})
            eff_h = max(float(dom_r.get("height", ch)), float(sh))
            eff_w = max(float(dom_r.get("width", cw)), float(sw))
            rect = Rect(
                x=float(dom_r.get("x", 0.0)),
                y=float(dom_r.get("y", 0.0)),
                width=eff_w,
                height=eff_h,
            )
            measured_rects.append((lyr_id, role, rect))

            if not safe_rect.contains(rect, tolerance=3.0):
                oob_ids.append(lyr_id)
                warnings.append(f"Layer {lyr_id} violates safe area bounds.")
            if grid_rect is not None and role in ("headline", "supporting_text") and not grid_rect.contains(rect, tolerance=3.0):
                oob_ids.append(lyr_id)
                warnings.append(f"Reel cover layer {lyr_id} extends outside 1080x1080 grid zone.")

            # Pixel contrast check
            fg_rgb = _hex_to_rgb(str(tm.get("text_color", "#171717")))
            bg_rgb = _sample_region_background_rgb(rendered_img, dom_r)
            ratio = wcag_contrast(fg_rgb, bg_rgb)
            if min_contrast_seen is None or ratio < min_contrast_seen:
                min_contrast_seen = ratio

            font_px = float(tm.get("font_size", 24))
            weight = int(tm.get("font_weight", 400))
            is_large = font_px >= 28.0 or (font_px >= 22.0 and weight >= 700)
            req_ratio = 3.0 if is_large else 4.5
            if ratio < req_ratio:
                contrast_ok = False
                low_contrast_ids.append(lyr_id)
                warnings.append(f"Contrast ratio {ratio}:1 below {req_ratio}:1 on {lyr_id}.")

        # Overlap checks between measured text boxes & protected face boxes
        face_ok = True
        for i, (id_a, role_a, rect_a) in enumerate(measured_rects):
            if role_a in ("headline", "supporting_text"):
                for f_rect in face_rects:
                    if rect_a.intersects(f_rect, tolerance=2.0):
                        face_ok = False
                        overlap_ids.append(id_a)
                        warnings.append(f"Text {id_a} overlaps protected face bounding box.")
            for id_b, _, rect_b in measured_rects[i + 1 :]:
                if rect_a.intersects(rect_b, tolerance=2.0):
                    overlap_ids.append(id_a)
                    overlap_ids.append(id_b)
                    warnings.append(f"Overlap detected between {id_a} and {id_b}.")

        safe_ok = len(oob_ids) == 0
        no_overflow = len(overflow_ids) == 0
        no_overlaps = len(overlap_ids) == 0

        passed = (
            resolution_exact
            and fonts_loaded
            and text_lock_ok
            and required_present
            and no_overflow
            and safe_ok
            and no_overlaps
            and face_ok
            and contrast_ok
        )

        checks = DocumentValidationChecks(
            schema_valid=True,
            resolution_exact=resolution_exact,
            safe_area_compliant=safe_ok,
            no_text_group_overlaps=no_overlaps,
            no_text_overflow=no_overflow,
            text_lock_verified=text_lock_ok,
            face_avoidance_verified=face_ok,
            reel_grid_crop_verified=safe_ok,
            fonts_verified=True,
            fonts_loaded=fonts_loaded,
            required_content_present=required_present,
            estimated_text_fit=no_overflow,
            contrast_min_ratio=min_contrast_seen,
        )
        return InspectionOutcome(
            validation=DocumentValidationResults(
                passed=passed,
                stage="quality_inspector_m4",
                attempts_used=attempts_used,
                checks=checks,
                warnings=warnings,
            ),
            overflow_layer_ids=list(dict.fromkeys(overflow_ids)),
            low_contrast_layer_ids=list(dict.fromkeys(low_contrast_ids)),
            out_of_bounds_layer_ids=list(dict.fromkeys(oob_ids)),
            overlapping_layer_ids=list(dict.fromkeys(overlap_ids)),
        )
