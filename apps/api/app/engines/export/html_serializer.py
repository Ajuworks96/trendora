from __future__ import annotations

import html
import json
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

from app.core.config import Settings
from app.engines.layout.constraints import Rect, map_face_boxes_to_canvas
from app.schemas.document import (
    CreativeDocument,
    DecorativeLayer,
    FrameLayer,
    GradientLayer,
    ImageLayer,
    ShapeLayer,
    TextLayer,
)

VIRTUAL_ORIGIN = "https://trendora.local"


def _build_local_font_faces(fonts_dir: Path, needed_families: set[str]) -> str:
    manifest_path = fonts_dir / "manifest.json"
    if not manifest_path.is_file():
        return ""
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    rules: list[str] = []
    lower_needed = {f.lower() for f in needed_families}

    for fam in raw.get("families", []):
        family_name = fam["family"]
        if lower_needed and family_name.lower() not in lower_needed:
            continue
        for entry in fam.get("files", []):
            rel = entry["relative_path"]
            file_path = (fonts_dir / rel).resolve()
            if not file_path.is_file():
                continue
            if entry.get("variable"):
                weight = "100 900"
            else:
                fname = entry["filename"].lower()
                weight = "700" if "bold" in fname else "100" if "thin" in fname else "400"
            encoded_rel = quote(rel, safe="/[]")
            uri = f"{VIRTUAL_ORIGIN}/fonts/{encoded_rel}"
            rules.append(
                f'@font-face {{ font-family: "{family_name}"; src: url("{uri}") format("truetype"); '
                f"font-weight: {weight}; font-display: block; }}"
            )
    return "\n".join(rules)


def _resolve_virtual_image_uri(layer: ImageLayer) -> str | None:
    if not layer.asset_id:
        return None
    preset = layer.treatment.preset
    w = max(200, min(1920, int(round(layer.dimensions.width))))
    h = max(200, min(1920, int(round(layer.dimensions.height))))
    if layer.image_url and "?" in layer.image_url:
        parsed = urlparse(layer.image_url)
        qs = parse_qs(parsed.query)
        preset = qs.get("preset", [preset])[0]
        if "w" in qs:
            w = max(200, min(1920, int(qs["w"][0])))
        if "h" in qs:
            h = max(200, min(1920, int(qs["h"][0])))
    return f"{VIRTUAL_ORIGIN}/assets/{quote(layer.asset_id, safe='')}/{w}x{h}/{quote(preset, safe='')}"


def _resolve_mask_radius(shape: str, width: float, radius_px: int) -> str:
    if shape in ("arch_top", "arch"):
        r = max(radius_px, int(round(width * 0.5)))
        return f"{r}px {r}px 12px 12px"
    if shape == "oval":
        return "9999px"
    return f"{radius_px}px"


def serialize_document_to_html(
    doc: CreativeDocument,
    *,
    settings: Settings,
) -> str:
    """Serialize CreativeDocument v1.0.0 into deterministic HTML referencing strictly virtual local URLs."""
    needed_families: set[str] = {
        doc.style_config.font_pairing.display,
        doc.style_config.font_pairing.body,
        doc.style_config.font_pairing.latin_fallback,
        "Inter",
        "Noto Sans Malayalam",
    }
    for lyr in doc.layers:
        if isinstance(lyr, TextLayer):
            needed_families.add(lyr.typography.font_family)
            needed_families.update(lyr.typography.fallback_families)

    font_css = _build_local_font_faces(settings.fonts_path, needed_families)

    bg = doc.canvas.background
    if bg.type == "linear_gradient" and len(bg.colors) >= 2:
        bg_css = f"linear-gradient({bg.angle_deg}deg, {', '.join(bg.colors)})"
    else:
        bg_css = bg.colors[0] if bg.colors else "#FAFAF7"

    image_layers = [lyr for lyr in doc.layers if isinstance(lyr, ImageLayer)]
    protected_faces_px: list[dict[str, float]] = []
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
                for rect in map_face_boxes_to_canvas(img_rect, ref.face_boxes_normalized, padding_ratio=0.15):
                    protected_faces_px.append(
                        {"x": rect.x, "y": rect.y, "width": rect.width, "height": rect.height}
                    )

    layer_html_parts: list[str] = []
    for layer in sorted(doc.layers, key=lambda item: item.z_index):
        rot = (
            f"transform: rotate({layer.transform.rotation_deg}deg); transform-origin: center center;"
            if layer.transform.rotation_deg
            else ""
        )
        base_css = (
            f"position:absolute; left:{layer.position.x}px; top:{layer.position.y}px; "
            f"width:{layer.dimensions.width}px; height:{layer.dimensions.height}px; "
            f"opacity:{layer.opacity}; z-index:{layer.z_index}; box-sizing:border-box; {rot}"
        )

        if isinstance(layer, ShapeLayer):
            radius = (
                "9999px"
                if layer.shape in ("circle", "pill")
                else _resolve_mask_radius(layer.shape, layer.dimensions.width, layer.border_radius_px)
            )
            border_css = (
                f"border:{layer.stroke.width_px}px solid {layer.stroke.color};"
                if layer.stroke
                else ""
            )
            shadow_css = (
                "box-shadow: 0 20px 50px rgba(23, 23, 23, 0.14);"
                if layer.group_id == "grp_polaroid"
                else ""
            )
            layer_html_parts.append(
                f'<div data-layer-id="{html.escape(layer.layer_id)}" '
                f'style="{base_css} background-color:{html.escape(layer.fill)}; border-radius:{radius}; {border_css} {shadow_css}"></div>'
            )

        elif isinstance(layer, FrameLayer):
            radius = _resolve_mask_radius(layer.shape, layer.dimensions.width, layer.border_radius_px)
            layer_html_parts.append(
                f'<div data-layer-id="{html.escape(layer.layer_id)}" '
                f'style="{base_css} background-color:{html.escape(layer.fill)}; '
                f'border:{layer.stroke.width_px}px solid {html.escape(layer.stroke.color)}; border-radius:{radius};"></div>'
            )

        elif isinstance(layer, DecorativeLayer):
            layer_html_parts.append(
                f'<div data-layer-id="{html.escape(layer.layer_id)}" '
                f'style="{base_css} background-color:{html.escape(layer.fill)}; border-radius:{layer.border_radius_px}px;"></div>'
            )

        elif isinstance(layer, ImageLayer):
            img_uri = _resolve_virtual_image_uri(layer)
            if not img_uri:
                continue
            radius = _resolve_mask_radius(layer.mask.shape, layer.dimensions.width, layer.mask.border_radius_px)
            focal_x = round(layer.crop.focal_point.x * 100.0, 2)
            focal_y = round(layer.crop.focal_point.y * 100.0, 2)
            layer_html_parts.append(
                f'<div data-layer-id="{html.escape(layer.layer_id)}" '
                f'style="{base_css} border-radius:{radius}; overflow:hidden;">'
                f'<img data-image-layer-id="{html.escape(layer.layer_id)}" '
                f'data-orig-w="{doc.assets[0].original_width if doc.assets else int(layer.dimensions.width)}" '
                f'data-orig-h="{doc.assets[0].original_height if doc.assets else int(layer.dimensions.height)}" '
                f'src="{html.escape(img_uri)}" alt="" '
                f'style="width:100%; height:100%; object-fit:cover; object-position:{focal_x}% {focal_y}%; display:block;" />'
                f"</div>"
            )

        elif isinstance(layer, GradientLayer):
            stops = ", ".join(layer.gradient.stops)
            layer_html_parts.append(
                f'<div data-layer-id="{html.escape(layer.layer_id)}" '
                f'style="{base_css} background:linear-gradient({layer.gradient.angle_deg}deg, {html.escape(stops)});"></div>'
            )

        elif isinstance(layer, TextLayer):
            t = layer.typography
            families = [t.font_family, *t.fallback_families]
            font_stack = ", ".join(f"'{f}'" for f in families) + ", sans-serif"
            escaped_text = html.escape(layer.text)
            justify = "center" if layer.role in ("eyebrow", "footer_badge") else "flex-start"
            locked_attr = (
                html.escape(layer.content_lock.locked_string_nfc, quote=True)
                if layer.content_lock.locked and layer.content_lock.locked_string_nfc
                else ""
            )
            inline_style = (
                f"{base_css} display:flex; flex-direction:column; justify-content:{justify}; "
                f"font-family:{font_stack}; font-size:{t.font_size_px}px; font-weight:{t.font_weight}; "
                f"line-height:{t.line_height}; letter-spacing:{t.letter_spacing_em}em; "
                f"color:{t.color}; text-align:{t.text_align}; "
                "white-space:pre-line; overflow-wrap:break-word; overflow:visible;"
            )
            layer_html_parts.append(
                f'<div data-layer-id="{html.escape(layer.layer_id)}" '
                f'data-layer-role="{html.escape(layer.role)}" '
                f'data-font-family="{html.escape(t.font_family)}" '
                f'data-text-color="{html.escape(t.color)}" '
                f'data-font-size="{t.font_size_px}" '
                f'data-font-weight="{t.font_weight}" '
                f'data-locked-nfc="{locked_attr}" '
                f'style="{html.escape(inline_style, quote=True)}">'
                f"{escaped_text}</div>"
            )

    faces_json = html.escape(json.dumps(protected_faces_px), quote=True)
    safe_json = html.escape(
        json.dumps(
            {
                "top": doc.canvas.safe_area.top,
                "right": doc.canvas.safe_area.right,
                "bottom": doc.canvas.safe_area.bottom,
                "left": doc.canvas.safe_area.left,
                "grid_crop_box": doc.canvas.safe_area.grid_crop_box.model_dump()
                if doc.canvas.safe_area.grid_crop_box
                else None,
            }
        ),
        quote=True,
    )

    return f"""<!DOCTYPE html>
<html lang="{html.escape(doc.language.primary)}">
<head>
<meta charset="utf-8" />
<style>
{font_css}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {doc.canvas.width}px;
  height: {doc.canvas.height}px;
  overflow: hidden;
  background: transparent;
}}
#trendora-canvas {{
  position: relative;
  width: {doc.canvas.width}px;
  height: {doc.canvas.height}px;
  overflow: hidden;
  background: {bg_css};
}}
</style>
</head>
<body>
<div id="trendora-canvas"
  data-width="{doc.canvas.width}"
  data-height="{doc.canvas.height}"
  data-format="{html.escape(doc.canvas.format_key)}"
  data-safe-area="{safe_json}"
  data-protected-faces="{faces_json}">
{chr(10).join(layer_html_parts)}
</div>
</body>
</html>"""
