from __future__ import annotations

import html
import math

from app.schemas.document import (
    CreativeDocument,
    DecorativeLayer,
    FrameLayer,
    GradientLayer,
    ImageLayer,
    ShapeLayer,
    TextLayer,
)


class SvgExportNotSupportedError(ValueError):
    """Raised when SVG is requested for a document containing raster images."""


def export_document_to_svg(doc: CreativeDocument) -> str:
    """Export compatible vector-only CreativeDocuments directly to standalone SVG."""
    if not doc.export_capabilities.svg or any(isinstance(lyr, ImageLayer) for lyr in doc.layers):
        raise SvgExportNotSupportedError(
            doc.export_capabilities.svg_disabled_reason
            or "SVG export is only available for vector-only compositions without raster photographs."
        )

    w = doc.canvas.width
    h = doc.canvas.height
    defs: list[str] = []
    body: list[str] = []

    bg = doc.canvas.background
    if bg.type == "linear_gradient" and len(bg.colors) >= 2:
        rad = math.radians(bg.angle_deg)
        x2 = round(50 + 50 * math.sin(rad), 1)
        y2 = round(50 - 50 * math.cos(rad), 1)
        stops = "".join(
            f'<stop offset="{round(idx * 100 / max(1, len(bg.colors) - 1), 1)}%" stop-color="{html.escape(c)}" />'
            for idx, c in enumerate(bg.colors)
        )
        defs.append(f'<linearGradient id="canvas_bg" x1="50%" y1="0%" x2="{x2}%" y2="{y2}%">{stops}</linearGradient>')
        body.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#canvas_bg)" />')
    else:
        fill = bg.colors[0] if bg.colors else "#FAFAF7"
        body.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{html.escape(fill)}" />')

    for lyr in sorted(doc.layers, key=lambda item: item.z_index):
        x = lyr.position.x
        y = lyr.position.y
        lw = lyr.dimensions.width
        lh = lyr.dimensions.height
        rot = (
            f' transform="rotate({lyr.transform.rotation_deg} {x + lw * 0.5} {y + lh * 0.5})"'
            if lyr.transform.rotation_deg
            else ""
        )

        if isinstance(lyr, ShapeLayer):
            rx = min(lw, lh) * 0.5 if lyr.shape in ("circle", "pill") else float(lyr.border_radius_px)
            stroke_attr = (
                f' stroke="{html.escape(lyr.stroke.color)}" stroke-width="{lyr.stroke.width_px}"'
                if lyr.stroke
                else ""
            )
            body.append(
                f'<rect x="{x}" y="{y}" width="{lw}" height="{lh}" rx="{rx}" '
                f'fill="{html.escape(lyr.fill)}" fill-opacity="{lyr.opacity}"{stroke_attr}{rot} />'
            )

        elif isinstance(lyr, FrameLayer):
            rx = min(lw * 0.5, float(lyr.border_radius_px))
            body.append(
                f'<rect x="{x}" y="{y}" width="{lw}" height="{lh}" rx="{rx}" '
                f'fill="none" stroke="{html.escape(lyr.stroke.color)}" stroke-width="{lyr.stroke.width_px}" '
                f'stroke-opacity="{lyr.opacity}"{rot} />'
            )

        elif isinstance(lyr, DecorativeLayer):
            body.append(
                f'<rect x="{x}" y="{y}" width="{lw}" height="{lh}" rx="{lyr.border_radius_px}" '
                f'fill="{html.escape(lyr.fill)}" fill-opacity="{lyr.opacity}"{rot} />'
            )

        elif isinstance(lyr, GradientLayer):
            grad_id = f"grad_{lyr.layer_id}"
            stops = "".join(
                f'<stop offset="{round(idx * 100 / max(1, len(lyr.gradient.stops) - 1), 1)}%" '
                f'stop-color="{html.escape(c)}" />'
                for idx, c in enumerate(lyr.gradient.stops)
            )
            defs.append(f'<linearGradient id="{grad_id}" x1="0%" y1="0%" x2="0%" y2="100%">{stops}</linearGradient>')
            body.append(
                f'<rect x="{x}" y="{y}" width="{lw}" height="{lh}" fill="url(#{grad_id})" opacity="{lyr.opacity}" />'
            )

        elif isinstance(lyr, TextLayer):
            t = lyr.typography
            lines = lyr.wrapped_lines if lyr.wrapped_lines else [lyr.text]
            anchor = "middle" if t.text_align == "center" else "end" if t.text_align == "right" else "start"
            tx = x + lw * 0.5 if anchor == "middle" else (x + lw if anchor == "end" else x)
            line_step = t.font_size_px * t.line_height
            first_baseline_y = y + t.font_size_px
            spans = "".join(
                f'<tspan x="{tx}" dy="{0 if idx == 0 else round(line_step, 1)}">'
                f"{html.escape(line + (' ' if idx < len(lines) - 1 else ''))}</tspan>"
                for idx, line in enumerate(lines)
            )
            font_stack = ", ".join([t.font_family, *t.fallback_families, "sans-serif"])
            body.append(
                f'<text x="{tx}" y="{first_baseline_y}" text-anchor="{anchor}" '
                f'font-family="{html.escape(font_stack)}" font-size="{t.font_size_px}" '
                f'font-weight="{t.font_weight}" fill="{html.escape(t.color)}" opacity="{lyr.opacity}">'
                f"{spans}</text>"
            )

    defs_block = f"<defs>{''.join(defs)}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"{defs_block}{''.join(body)}</svg>"
    )
