from __future__ import annotations

from app.core.config import Settings
from app.engines.inspector.checks import InspectionOutcome, wcag_contrast
from app.engines.typography.metrics import fit_text_block
from app.schemas.document import (
    CreativeDocument,
    CreativeLayer,
    DimensionsPx,
    GradientLayer,
    GradientSpec,
    PositionPx,
    ShapeLayer,
    TextLayer,
)


def _best_high_contrast_ink(bg_hex: str) -> str:
    cleaned = bg_hex.strip().lstrip("#")
    if len(cleaned) != 6:
        return "#171717"
    rgb = (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    return "#FAFAF7" if wcag_contrast(rgb, (250, 250, 247)) >= wcag_contrast(rgb, (23, 23, 23)) else "#171717"


def propose_repaired_document(
    doc: CreativeDocument,
    outcome: InspectionOutcome,
    settings: Settings,
) -> CreativeDocument:
    """Apply targeted bounded repairs for overflow, contrast, or safe-area clipping."""
    new_layers: list[CreativeLayer] = [lyr.model_copy(deep=True) for lyr in doc.layers]
    overflow_set = set(outcome.overflow_layer_ids)
    low_contrast_set = set(outcome.low_contrast_layer_ids)
    oob_set = set(outcome.out_of_bounds_layer_ids)
    overlap_set = set(outcome.overlapping_layer_ids)

    safe = doc.canvas.safe_area
    max_x = float(doc.canvas.width - safe.right)
    max_y = float(doc.canvas.height - safe.bottom)
    min_x = float(safe.left)
    min_y = float(safe.top)
    if doc.canvas.format_key == "reel_cover" and safe.grid_crop_box is not None:
        min_y = max(min_y, float(safe.grid_crop_box.y + 40))
        max_y = min(max_y, float(safe.grid_crop_box.y + safe.grid_crop_box.height - 40))

    # 1. Strengthen existing scrim gradients if any low-contrast issue appeared
    if low_contrast_set:
        has_gradient = any(isinstance(lyr, GradientLayer) for lyr in new_layers)
        if has_gradient:
            for lyr in new_layers:
                if isinstance(lyr, GradientLayer):
                    lyr.opacity = 1.0
                    lyr.gradient = GradientSpec(
                        kind="linear",
                        angle_deg=lyr.gradient.angle_deg,
                        stops=["rgba(10,10,10,0.45)", "rgba(10,10,10,0.96)"],
                    )
        else:
            # Inject protective high-contrast backdrop behind the low-contrast text layers
            lowest_text_z = min(
                (lyr.z_index for lyr in new_layers if isinstance(lyr, TextLayer) and lyr.layer_id in low_contrast_set),
                default=5,
            )
            text_boxes = [
                lyr
                for lyr in new_layers
                if isinstance(lyr, TextLayer) and lyr.layer_id in low_contrast_set
            ]
            if text_boxes:
                bx0 = max(min_x, min(t.position.x for t in text_boxes) - 20.0)
                by0 = max(min_y, min(t.position.y for t in text_boxes) - 16.0)
                bx1 = min(max_x, max(t.position.x + t.dimensions.width for t in text_boxes) + 20.0)
                by1 = min(max_y, max(t.position.y + t.dimensions.height for t in text_boxes) + 16.0)
                plate = ShapeLayer(
                    layer_id=f"lyr_contrast_guard_{lowest_text_z}",
                    z_index=max(1, lowest_text_z),
                    shape="rectangle",
                    position=PositionPx(x=round(bx0, 1), y=round(by0, 1)),
                    dimensions=DimensionsPx(width=round(max(80.0, bx1 - bx0), 1), height=round(max(48.0, by1 - by0), 1)),
                    opacity=0.92,
                    fill=doc.style_config.palette.surface,
                    border_radius_px=16,
                )
                for lyr in new_layers:
                    if lyr.z_index >= lowest_text_z:
                        lyr.z_index += 1
                new_layers.append(plate)

    # 2. Repair overflowing, colliding, or low-contrast TextLayers
    best_ink_on_surface = _best_high_contrast_ink(doc.style_config.palette.surface)
    for lyr in new_layers:
        if not isinstance(lyr, TextLayer):
            continue

        if lyr.layer_id in low_contrast_set:
            if any(isinstance(item, GradientLayer) for item in new_layers):
                lyr.typography.color = "#FAFAF7"
            else:
                lyr.typography.color = best_ink_on_surface

        if lyr.layer_id in oob_set:
            w_clamped = min(lyr.dimensions.width, max_x - min_x)
            x_clamped = max(min_x, min(lyr.position.x, max_x - w_clamped))
            y_clamped = max(min_y, min(lyr.position.y, max_y - min(lyr.dimensions.height, max_y - min_y)))
            h_clamped = min(lyr.dimensions.height, max_y - y_clamped)
            lyr.position = PositionPx(x=round(x_clamped, 1), y=round(y_clamped, 1))
            lyr.dimensions = DimensionsPx(width=round(w_clamped, 1), height=round(max(36.0, h_clamped), 1))

        if lyr.layer_id in overflow_set or lyr.layer_id in overlap_set:
            shrunk_pref = max(14, int(round(lyr.typography.font_size_px * 0.84)))
            fitted = fit_text_block(
                text=lyr.text,
                font_family=lyr.typography.font_family,
                fallback_families=lyr.typography.fallback_families,
                font_weight=lyr.typography.font_weight,
                box_width_px=max(80.0, lyr.dimensions.width - 8.0),
                max_height_px=max(36.0, lyr.dimensions.height),
                preferred_font_px=shrunk_pref,
                min_font_px=12 if lyr.role != "headline" else 22,
                line_height=lyr.typography.line_height,
                requested_letter_spacing_em=lyr.typography.letter_spacing_em,
                fonts_dir=str(settings.fonts_path),
                is_display_role=lyr.role == "headline",
            )
            lyr.typography.font_size_px = fitted.font_size_px
            lyr.typography.line_height = fitted.line_height
            lyr.typography.letter_spacing_em = fitted.letter_spacing_em
            lyr.wrapped_lines = fitted.wrapped_lines
            lyr.estimated_text_height_px = fitted.estimated_height_px

    return doc.model_copy(update={"layers": new_layers})
