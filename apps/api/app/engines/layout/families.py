from __future__ import annotations

import hashlib
from typing import Literal, Optional

from app.engines.composition.asset_ingest import StoredAssetMeta
from app.engines.composition.grading import DEFAULT_TREATMENT_BY_PRESET
from app.engines.layout.constraints import Rect, get_core_safe_bounds, map_face_boxes_to_canvas
from app.engines.typography.metrics import fit_text_block
from app.engines.typography.shaping import has_malayalam_script
from app.schemas.creative import CreativeSpecification, HierarchyPlan
from app.schemas.document import (
    CropSpec,
    CuratedStyleDefinition,
    DecorativeLayer,
    FrameLayer,
    GradientLayer,
    GradientSpec,
    ImageLayer,
    LayerContentLock,
    LayerTransform,
    MaskSpec,
    PositionPx,
    DimensionsPx,
    ShapeLayer,
    StrokeSpec,
    StyleImageTreatment,
    TextLayer,
    TextLayerTypography,
    CreativeLayer,
)
from app.schemas.system import OutputFormatSpec


def _choose_treatment(
    spec: CreativeSpecification,
    style: CuratedStyleDefinition,
) -> StyleImageTreatment:
    if spec.variation_strategy == "visual_storyteller":
        if spec.category in ("cinematic",):
            return DEFAULT_TREATMENT_BY_PRESET["cinematic_noir"]
        return style.image_treatment
    if spec.variation_strategy == "editorial_clarity":
        return DEFAULT_TREATMENT_BY_PRESET["studio_clean"]
    # bold_poster uses clean crisp contrast without muddying saturated color blocks
    return DEFAULT_TREATMENT_BY_PRESET["warm_editorial"]


def _resolve_photo_url(
    photo_asset: Optional[StoredAssetMeta],
    treatment: StyleImageTreatment,
    width: float,
    height: float,
) -> Optional[str]:
    if photo_asset is None:
        return None
    w_px = max(240, min(1440, int(round(width))))
    h_px = max(240, min(1440, int(round(height))))
    return f"/api/v1/assets/{photo_asset.asset_id}/file?preset={treatment.preset}&w={w_px}&h={h_px}"


def _build_locked_meta(segment_text: str, locked_segments: list[str]) -> LayerContentLock:
    matched = next((seg for seg in locked_segments if seg and seg in segment_text), None)
    if matched:
        return LayerContentLock(
            locked=True,
            reason="text_lock",
            locked_string_nfc=matched,
            preserve_case=True,
        )
    return LayerContentLock(locked=False)


def _stack_typography_in_box(
    *,
    box: Rect,
    spec: CreativeSpecification,
    fonts_dir: str,
    locked_segments: list[str],
    z_start: int,
    vertical_align: Literal["top", "center", "bottom"] = "bottom",
    text_align_override: Optional[Literal["left", "center", "right"]] = None,
    primary_color_override: Optional[str] = None,
    secondary_color_override: Optional[str] = None,
    headline_scale_factor: float = 1.0,
    eyebrow_pill_color: Optional[str] = None,
    add_rule_above_headline: bool = False,
) -> tuple[list[CreativeLayer], bool, bool]:
    """Fit and vertically stack eyebrow -> headline -> supporting -> footer inside box without overlaps."""
    align = text_align_override or spec.typography.alignment
    primary_color = primary_color_override or spec.colors.text_primary_hex
    secondary_color = secondary_color_override or spec.colors.text_secondary_hex
    gutter = 24.0 if box.height >= 420 else 18.0

    eyebrow = (spec.copy.eyebrow or "").strip()
    headline = spec.copy.headline.strip()
    supporting = (spec.copy.supporting_text or "").strip()
    footer = (spec.copy.footer_badge or "").strip()

    # Reserve compact slots cleanly for auxiliary roles before fitting headline & body
    eyebrow_budget = min(56.0, box.height * 0.14) if eyebrow else 0.0
    footer_budget = min(48.0, box.height * 0.12) if footer else 0.0
    rule_h = 18.0 if add_rule_above_headline else 0.0

    active_gaps = (
        (1 if eyebrow else 0)
        + (1 if supporting else 0)
        + (1 if footer else 0)
    )
    reserved = eyebrow_budget + footer_budget + rule_h + active_gaps * gutter
    core_budget = max(120.0, box.height - reserved)

    if supporting:
        headline_budget = core_budget * 0.60
    else:
        headline_budget = core_budget

    display_ml = has_malayalam_script(headline)
    pref_headline = int(
        round(
            (64 if display_ml else 78)
            * headline_scale_factor
            * (0.86 if box.height < 420 else 1.0)
        )
    )

    fitted_eyebrow = (
        fit_text_block(
            text=eyebrow,
            font_family=spec.typography.latin_companion if not has_malayalam_script(eyebrow) else spec.typography.body_font,
            fallback_families=[spec.typography.body_font, "Inter"],
            font_weight=700,
            box_width_px=box.width - (24.0 if eyebrow_pill_color else 0.0),
            max_height_px=max(32.0, eyebrow_budget),
            preferred_font_px=22,
            min_font_px=15,
            line_height=1.35,
            requested_letter_spacing_em=0.10 if not has_malayalam_script(eyebrow) else 0.0,
            fonts_dir=fonts_dir,
        )
        if eyebrow
        else None
    )

    fitted_headline = fit_text_block(
        text=headline,
        font_family=spec.typography.display_font if display_ml else spec.typography.display_font,
        fallback_families=[spec.typography.latin_companion, "Noto Sans Malayalam", "Inter"],
        font_weight=700,
        box_width_px=box.width,
        max_height_px=headline_budget,
        preferred_font_px=pref_headline,
        min_font_px=24 if box.height < 420 else 26,
        line_height=spec.typography.line_height_display,
        requested_letter_spacing_em=-0.025 if not display_ml else 0.0,
        fonts_dir=fonts_dir,
        is_display_role=True,
    )

    # Give any leftover headline height directly to supporting text;
    # if long headline didn't fit 60% budget, expand headline budget to up to 78% cleanly.
    if not fitted_headline.fits_box and supporting:
        expanded_headline_budget = core_budget * 0.78
        fitted_headline = fit_text_block(
            text=headline,
            font_family=spec.typography.display_font,
            fallback_families=[spec.typography.latin_companion, "Noto Sans Malayalam", "Inter"],
            font_weight=700,
            box_width_px=box.width,
            max_height_px=expanded_headline_budget,
            preferred_font_px=pref_headline,
            min_font_px=22,
            line_height=spec.typography.line_height_display,
            requested_letter_spacing_em=-0.025 if not display_ml else 0.0,
            fonts_dir=fonts_dir,
            is_display_role=True,
        )

    supporting_budget = max(56.0, core_budget - fitted_headline.estimated_height_px)
    fitted_supporting = (
        fit_text_block(
            text=supporting,
            font_family=spec.typography.body_font,
            fallback_families=[spec.typography.latin_companion, "Noto Sans Malayalam", "Inter"],
            font_weight=400,
            box_width_px=box.width,
            max_height_px=supporting_budget,
            preferred_font_px=32 if box.height >= 420 else 26,
            min_font_px=15,
            line_height=spec.typography.line_height_body,
            requested_letter_spacing_em=0.0,
            fonts_dir=fonts_dir,
        )
        if supporting
        else None
    )

    fitted_footer = (
        fit_text_block(
            text=footer,
            font_family=spec.typography.body_font if has_malayalam_script(footer) else spec.typography.latin_companion,
            fallback_families=[spec.typography.latin_companion, "Inter"],
            font_weight=600,
            box_width_px=box.width,
            max_height_px=max(32.0, footer_budget),
            preferred_font_px=22,
            min_font_px=15,
            line_height=1.35,
            requested_letter_spacing_em=0.04 if not has_malayalam_script(footer) else 0.0,
            fonts_dir=fonts_dir,
        )
        if footer
        else None
    )

    blocks: list[tuple[str, float, object]] = []
    if fitted_eyebrow is not None:
        h = min(eyebrow_budget, fitted_eyebrow.estimated_height_px + (14.0 if eyebrow_pill_color else 4.0))
        blocks.append(("eyebrow", h, fitted_eyebrow))
    if add_rule_above_headline:
        blocks.append(("rule", 3.0, None))
    blocks.append(("headline", min(box.height * 0.78, fitted_headline.estimated_height_px), fitted_headline))
    if fitted_supporting is not None:
        blocks.append(("supporting_text", fitted_supporting.estimated_height_px, fitted_supporting))
    if fitted_footer is not None:
        blocks.append(("footer_badge", min(footer_budget, fitted_footer.estimated_height_px + 4.0), fitted_footer))

    # Scale gaps gently if stack slightly exceeds box.height so zero bottom spillover occurs
    total_content_h = sum(item[1] for item in blocks)
    gap_count = max(0, len(blocks) - 1)
    effective_gap = gutter
    if total_content_h + gap_count * gutter > box.height and gap_count > 0:
        effective_gap = max(12.0, (box.height - total_content_h) / gap_count)

    stack_h = total_content_h + gap_count * effective_gap
    if vertical_align == "top":
        cursor_y = box.y
    elif vertical_align == "center":
        cursor_y = box.y + max(0.0, (box.height - stack_h) * 0.5)
    else:
        cursor_y = box.y + max(0.0, box.height - stack_h)

    layers: list[CreativeLayer] = []
    all_fit = fitted_headline.fits_box
    all_fonts = fitted_headline.font_verified
    z = z_start

    for role, item_h, fit_res in blocks:
        if role == "rule":
            rule_w = min(96.0, box.width * 0.16)
            rule_x = (
                box.x
                if align == "left"
                else box.x + (box.width - rule_w) * 0.5
                if align == "center"
                else box.right - rule_w
            )
            layers.append(
                DecorativeLayer(
                    layer_id=f"lyr_rule_{z}",
                    z_index=z,
                    group_id="grp_copy_main",
                    motif="hairline_rule",
                    position=PositionPx(x=round(rule_x, 1), y=round(cursor_y, 1)),
                    dimensions=DimensionsPx(width=round(rule_w, 1), height=3.0),
                    alignment=align,
                    opacity=0.88,
                    fill=spec.colors.accent_hex,
                )
            )
            z += 1
            cursor_y += item_h + effective_gap
            continue

        assert fit_res is not None
        all_fit = all_fit and fit_res.fits_box
        all_fonts = all_fonts and fit_res.font_verified

        if role == "eyebrow" and eyebrow_pill_color:
            pill_w = min(box.width, max(190.0, len(fit_res.text_nfc) * fit_res.font_size_px * 0.80 + 44.0))
            pill_x = (
                box.x
                if align == "left"
                else box.x + (box.width - pill_w) * 0.5
                if align == "center"
                else box.right - pill_w
            )
            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_eyebrow_pill_{z}",
                    z_index=z,
                    group_id="grp_copy_main",
                    shape="pill",
                    position=PositionPx(x=round(pill_x, 1), y=round(cursor_y - 4.0, 1)),
                    dimensions=DimensionsPx(width=round(pill_w, 1), height=round(item_h, 1)),
                    alignment=align,
                    opacity=1.0,
                    fill=eyebrow_pill_color,
                    border_radius_px=999,
                )
            )
            z += 1
            text_x = pill_x + 14.0
            text_w = max(80.0, pill_w - 28.0)
            color = "#FAFAF7" if eyebrow_pill_color.upper() in ("#3455DB", "#171717", "#141311") else "#171717"
            text_align: Literal["left", "center", "right"] = "center"
        else:
            text_x = box.x
            text_w = box.width
            # Use high-contrast accessible eyebrow tint on light/warm backgrounds
            accessible_eyebrow = (
                "#B93B25"
                if spec.colors.accent_hex.upper() == "#FF765F" and spec.colors.polarity != "dark"
                else primary_color
                if spec.colors.accent_hex.upper() in ("#F6DF85", "#B8DDAD", "#DDD6FE")
                and spec.colors.polarity != "dark"
                else spec.colors.accent_hex
            )
            color = (
                accessible_eyebrow
                if role == "eyebrow"
                else primary_color
                if role == "headline"
                else secondary_color
            )
            text_align = align

        font_family = (
            spec.typography.display_font
            if role == "headline"
            else spec.typography.body_font
            if has_malayalam_script(fit_res.text_nfc) or role == "supporting_text"
            else spec.typography.latin_companion
        )

        # Clamp strictly to bottom of box in case of rounding
        clamped_y = min(cursor_y, max(box.y, box.bottom - item_h))
        layers.append(
            TextLayer(
                layer_id=f"lyr_{role}_{z}",
                z_index=z,
                group_id="grp_copy_main",
                role=role,  # type: ignore[arg-type]
                text=fit_res.text_nfc,
                wrapped_lines=fit_res.wrapped_lines,
                estimated_text_height_px=fit_res.estimated_height_px,
                position=PositionPx(x=round(text_x, 1), y=round(clamped_y, 1)),
                dimensions=DimensionsPx(width=round(text_w, 1), height=round(min(item_h, box.bottom - clamped_y), 1)),
                alignment=text_align,
                opacity=1.0,
                content_lock=_build_locked_meta(fit_res.text_nfc, locked_segments),
                typography=TextLayerTypography(
                    font_family=font_family,
                    fallback_families=[spec.typography.latin_companion, "Noto Sans Malayalam", "Inter"],
                    font_size_px=fit_res.font_size_px,
                    font_weight=700 if role in ("headline", "eyebrow") else 600 if role == "footer_badge" else 400,
                    line_height=fit_res.line_height,
                    letter_spacing_em=fit_res.letter_spacing_em,
                    color=color,
                    text_align=text_align,
                ),
            )
        )
        z += 1
        cursor_y = clamped_y + item_h + effective_gap

    return layers, all_fit, all_fonts


def build_layers_for_specification(
    *,
    spec: CreativeSpecification,
    hierarchy: HierarchyPlan,
    format_spec: OutputFormatSpec,
    style: CuratedStyleDefinition,
    photo_asset: Optional[StoredAssetMeta],
    fonts_dir: str,
    locked_segments: list[str],
) -> tuple[list[CreativeLayer], str, bool, bool]:
    """Compile a semantic CreativeSpecification into resolved layered pixel primitives."""
    core = get_core_safe_bounds(format_spec)
    w, h = float(format_spec.width), float(format_spec.height)
    is_landscape = w > h
    has_photo = photo_asset is not None
    treatment = _choose_treatment(spec, style)
    family = hierarchy.composition_type

    layers: list[CreativeLayer] = []
    z = 1

    def focal_point_from_asset() -> PositionPx:
        if photo_asset and photo_asset.face_boxes_normalized:
            fb = photo_asset.face_boxes_normalized[0]
            return PositionPx(x=round(fb.x + fb.width * 0.5, 3), y=round(fb.y + fb.height * 0.42, 3))
        return PositionPx(x=0.5, y=0.35)

    # 1. ARCHED PORTRAIT FRAME
    if family == "arched_portrait_frame":
        if is_landscape:
            arch_w = round(core.width * 0.38, 1)
            arch_h = round(core.height * 0.90, 1)
            arch_x = round(core.right - arch_w, 1)
            arch_y = round(core.y + (core.height - arch_h) * 0.5, 1)
            text_box = Rect(x=core.x, y=core.y + 12.0, width=core.width - arch_w - 48.0, height=core.height - 24.0)
            v_align: Literal["top", "center", "bottom"] = "center"
            t_align: Literal["left", "center", "right"] = "left"
        else:
            tall_story = core.height > core.width * 1.15
            arch_w = round(min(core.width * (0.78 if tall_story else 0.72), core.height * 0.56), 1)
            arch_h = round(core.height * (0.54 if tall_story else 0.48), 1)
            arch_x = round(core.x + (core.width - arch_w) * 0.5, 1)
            arch_y = round(core.y, 1)
            text_box = Rect(
                x=core.x,
                y=arch_y + arch_h + 28.0,
                width=core.width,
                height=max(140.0, core.bottom - (arch_y + arch_h + 28.0)),
            )
            v_align = "center"
            t_align = "center"

        radius = int(round(arch_w * 0.5))
        if has_photo and photo_asset is not None:
            layers.append(
                ImageLayer(
                    layer_id=f"lyr_arch_photo_{z}",
                    z_index=z,
                    asset_id=photo_asset.asset_id,
                    image_url=_resolve_photo_url(photo_asset, treatment, arch_w, arch_h),
                    position=PositionPx(x=arch_x, y=arch_y),
                    dimensions=DimensionsPx(width=arch_w, height=arch_h),
                    alignment="center",
                    crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                    mask=MaskSpec(shape="arch_top", border_radius_px=radius),
                    treatment=treatment,
                    content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
                )
            )
        else:
            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_arch_shape_{z}",
                    z_index=z,
                    shape="arch",
                    position=PositionPx(x=arch_x, y=arch_y),
                    dimensions=DimensionsPx(width=arch_w, height=arch_h),
                    alignment="center",
                    opacity=0.25,
                    fill=spec.colors.accent_hex,
                    border_radius_px=radius,
                )
            )
        z += 1
        layers.append(
            FrameLayer(
                layer_id=f"lyr_arch_frame_{z}",
                z_index=z,
                shape="arch_top",
                position=PositionPx(x=arch_x - 8.0, y=arch_y - 8.0),
                dimensions=DimensionsPx(width=arch_w + 16.0, height=arch_h + 16.0),
                alignment="center",
                opacity=0.55,
                stroke=StrokeSpec(color=spec.colors.accent_hex, width_px=2.0),
                border_radius_px=radius + 8,
            )
        )
        z += 1
        txt_layers, fit_ok, font_ok = _stack_typography_in_box(
            box=text_box,
            spec=spec,
            fonts_dir=fonts_dir,
            locked_segments=locked_segments,
            z_start=z,
            vertical_align=v_align,
            text_align_override=t_align,
            headline_scale_factor=1.12 if (not is_landscape and core.height > core.width * 1.15) else 1.0,
            add_rule_above_headline=True,
        )
        layers.extend(txt_layers)
        return layers, family, fit_ok, font_ok

    # 2. POLAROID SCRAPBOOK
    if family == "polaroid_scrapbook":
        tilt = -2.2
        if is_landscape:
            card_w = round(core.width * 0.42, 1)
            card_h = round(core.height * 0.88, 1)
            card_x = round(core.x + 12.0, 1)
            card_y = round(core.y + (core.height - card_h) * 0.5, 1)
            text_box = Rect(
                x=card_x + card_w + 48.0,
                y=core.y + 12.0,
                width=core.right - (card_x + card_w + 48.0),
                height=core.height - 24.0,
            )
            v_align = "center"
            t_align = "left"
        else:
            card_w = round(min(core.width * 0.80, core.height * 0.56), 1)
            card_h = round(core.height * 0.50, 1)
            card_x = round(core.x + (core.width - card_w) * 0.5, 1)
            card_y = round(core.y + 14.0, 1)
            text_box = Rect(
                x=core.x,
                y=card_y + card_h + 36.0,
                width=core.width,
                height=max(140.0, core.bottom - (card_y + card_h + 36.0)),
            )
            v_align = "top"
            t_align = "center"

        pad = 24.0
        layers.append(
            ShapeLayer(
                layer_id=f"lyr_polaroid_card_{z}",
                z_index=z,
                group_id="grp_polaroid",
                shape="rectangle",
                position=PositionPx(x=card_x, y=card_y),
                dimensions=DimensionsPx(width=card_w, height=card_h),
                alignment="center",
                fill="#FAFAF7",
                stroke=StrokeSpec(color="#E6E2D8", width_px=2.0),
                border_radius_px=8,
                transform=LayerTransform(rotation_deg=tilt),
            )
        )
        z += 1
        img_w = max(120.0, card_w - pad * 2.0)
        img_h = max(120.0, card_h - pad * 3.2)
        if has_photo and photo_asset is not None:
            layers.append(
                ImageLayer(
                    layer_id=f"lyr_polaroid_photo_{z}",
                    z_index=z,
                    group_id="grp_polaroid",
                    asset_id=photo_asset.asset_id,
                    image_url=_resolve_photo_url(photo_asset, treatment, img_w, img_h),
                    position=PositionPx(x=round(card_x + pad, 1), y=round(card_y + pad, 1)),
                    dimensions=DimensionsPx(width=round(img_w, 1), height=round(img_h, 1)),
                    alignment="center",
                    crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                    mask=MaskSpec(shape="polaroid", border_radius_px=4),
                    treatment=treatment,
                    transform=LayerTransform(rotation_deg=tilt),
                    content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
                )
            )
        else:
            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_polaroid_inset_{z}",
                    z_index=z,
                    group_id="grp_polaroid",
                    shape="rectangle",
                    position=PositionPx(x=round(card_x + pad, 1), y=round(card_y + pad, 1)),
                    dimensions=DimensionsPx(width=round(img_w, 1), height=round(img_h, 1)),
                    alignment="center",
                    opacity=0.35,
                    fill=spec.colors.accent_hex,
                    transform=LayerTransform(rotation_deg=tilt),
                )
            )
        z += 1
        layers.append(
            DecorativeLayer(
                layer_id=f"lyr_tape_top_{z}",
                z_index=z,
                group_id="grp_polaroid",
                motif="tape_strip",
                position=PositionPx(x=round(card_x + card_w * 0.5 - 64.0, 1), y=round(card_y - 14.0, 1)),
                dimensions=DimensionsPx(width=128.0, height=30.0),
                alignment="center",
                opacity=0.82,
                fill=spec.colors.accent_hex,
                border_radius_px=3,
                transform=LayerTransform(rotation_deg=1.8),
            )
        )
        z += 1
        txt_layers, fit_ok, font_ok = _stack_typography_in_box(
            box=text_box,
            spec=spec,
            fonts_dir=fonts_dir,
            locked_segments=locked_segments,
            z_start=z,
            vertical_align=v_align,
            text_align_override=t_align,
            eyebrow_pill_color=spec.colors.accent_hex,
        )
        layers.extend(txt_layers)
        return layers, family, fit_ok, font_ok

    # 3. LETTERBOX CINEMA
    if family == "letterbox_cinema":
        frame_w = round(core.width * (0.76 if is_landscape else 1.0), 1)
        frame_x = round(core.x + (core.width - frame_w) * 0.5, 1)
        cinema_h = round(min(core.height * 0.46, frame_w / 2.2), 1)
        cinema_y = round(core.y + 12.0, 1)
        layers.append(
            FrameLayer(
                layer_id=f"lyr_outer_cinema_border_{z}",
                z_index=z,
                shape="rectangle",
                position=PositionPx(x=36.0, y=36.0),
                dimensions=DimensionsPx(width=w - 72.0, height=h - 72.0),
                alignment="center",
                opacity=0.25,
                stroke=StrokeSpec(color=spec.colors.accent_hex, width_px=2.0),
            )
        )
        z += 1
        if has_photo and photo_asset is not None:
            layers.append(
                ImageLayer(
                    layer_id=f"lyr_cinema_still_{z}",
                    z_index=z,
                    asset_id=photo_asset.asset_id,
                    image_url=_resolve_photo_url(photo_asset, treatment, frame_w, cinema_h),
                    position=PositionPx(x=frame_x, y=cinema_y),
                    dimensions=DimensionsPx(width=frame_w, height=cinema_h),
                    alignment="center",
                    crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                    mask=MaskSpec(shape="rectangle", border_radius_px=4),
                    treatment=treatment,
                    content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
                )
            )
        else:
            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_cinema_plate_{z}",
                    z_index=z,
                    shape="rectangle",
                    position=PositionPx(x=frame_x, y=cinema_y),
                    dimensions=DimensionsPx(width=frame_w, height=cinema_h),
                    alignment="center",
                    fill=spec.colors.surface_hex,
                    stroke=StrokeSpec(color=spec.colors.accent_hex, width_px=2.0),
                    border_radius_px=4,
                )
            )
        z += 1
        text_box = Rect(
            x=core.x,
            y=cinema_y + cinema_h + 32.0,
            width=core.width,
            height=max(140.0, core.bottom - (cinema_y + cinema_h + 32.0)),
        )
        txt_layers, fit_ok, font_ok = _stack_typography_in_box(
            box=text_box,
            spec=spec,
            fonts_dir=fonts_dir,
            locked_segments=locked_segments,
            z_start=z,
            vertical_align="center",
            text_align_override="center",
            add_rule_above_headline=True,
        )
        layers.extend(txt_layers)
        return layers, family, fit_ok, font_ok

    # 4. ASYMMETRIC SPLIT PANEL
    if family == "asymmetric_split_panel":
        if is_landscape:
            panel_w = round(w * 0.48, 1)
            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_split_block_{z}",
                    z_index=z,
                    shape="rectangle",
                    position=PositionPx(x=0.0, y=0.0),
                    dimensions=DimensionsPx(width=panel_w, height=h),
                    alignment="left",
                    fill=spec.colors.surface_hex,
                )
            )
            z += 1
            if has_photo and photo_asset is not None:
                img_x = round(panel_w + 32.0, 1)
                img_y = round(core.y, 1)
                img_w = round(core.right - img_x, 1)
                img_h = round(core.height, 1)
                layers.append(
                    ImageLayer(
                        layer_id=f"lyr_split_photo_{z}",
                        z_index=z,
                        asset_id=photo_asset.asset_id,
                        image_url=_resolve_photo_url(photo_asset, treatment, img_w, img_h),
                        position=PositionPx(x=img_x, y=img_y),
                        dimensions=DimensionsPx(width=img_w, height=img_h),
                        alignment="right",
                        crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                        mask=MaskSpec(shape="rounded", border_radius_px=24),
                        treatment=treatment,
                        content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
                    )
                )
                z += 1
            text_box = Rect(
                x=core.x,
                y=core.y + 12.0,
                width=max(260.0, panel_w - core.x - 40.0),
                height=core.height - 24.0,
            )
        else:
            img_h = round(core.height * 0.46, 1) if has_photo else 0.0
            if has_photo and photo_asset is not None:
                layers.append(
                    ImageLayer(
                        layer_id=f"lyr_split_photo_{z}",
                        z_index=z,
                        asset_id=photo_asset.asset_id,
                        image_url=_resolve_photo_url(photo_asset, treatment, core.width, img_h),
                        position=PositionPx(x=core.x, y=core.y),
                        dimensions=DimensionsPx(width=core.width, height=img_h),
                        alignment="center",
                        crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                        mask=MaskSpec(shape="rounded", border_radius_px=24),
                        treatment=treatment,
                        content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
                    )
                )
                z += 1
                card_y = round(core.y + img_h + 24.0, 1)
                card_h = round(core.bottom - card_y, 1)
            else:
                card_y = round(core.y, 1)
                card_h = round(core.height, 1)

            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_split_panel_{z}",
                    z_index=z,
                    shape="rectangle",
                    position=PositionPx(x=core.x, y=card_y),
                    dimensions=DimensionsPx(width=core.width, height=card_h),
                    alignment="left",
                    fill=spec.colors.surface_hex,
                    border_radius_px=28,
                )
            )
            z += 1
            text_box = Rect(
                x=core.x + 36.0,
                y=card_y + 28.0,
                width=max(200.0, core.width - 72.0),
                height=max(120.0, card_h - 56.0),
            )

        txt_layers, fit_ok, font_ok = _stack_typography_in_box(
            box=text_box,
            spec=spec,
            fonts_dir=fonts_dir,
            locked_segments=locked_segments,
            z_start=z,
            vertical_align="center",
            text_align_override="left",
            eyebrow_pill_color=spec.colors.accent_hex,
            headline_scale_factor=1.04 if not has_photo else 0.94,
        )
        layers.extend(txt_layers)
        return layers, family, fit_ok, font_ok

    # 5. FULL BLEED ATMOSPHERIC
    if family == "full_bleed_atmospheric":
        if has_photo and photo_asset is not None:
            full_rect = Rect(x=0.0, y=0.0, width=w, height=h)
            layers.append(
                ImageLayer(
                    layer_id=f"lyr_bleed_photo_{z}",
                    z_index=z,
                    asset_id=photo_asset.asset_id,
                    image_url=_resolve_photo_url(photo_asset, treatment, w, h),
                    position=PositionPx(x=0.0, y=0.0),
                    dimensions=DimensionsPx(width=w, height=h),
                    alignment="center",
                    crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                    mask=MaskSpec(shape="rectangle", border_radius_px=0),
                    treatment=treatment,
                    content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
                )
            )
            z += 1

            # Directional luminance-stabilized scrim protecting headline contrast
            scrim_y = round(h * 0.44 if not is_landscape else 0.0, 1)
            layers.append(
                GradientLayer(
                    layer_id=f"lyr_scrim_{z}",
                    z_index=z,
                    position=PositionPx(x=0.0, y=scrim_y),
                    dimensions=DimensionsPx(
                        width=round(w * 0.68, 1) if is_landscape else w,
                        height=round(h - scrim_y, 1),
                    ),
                    alignment="left",
                    opacity=0.92,
                    gradient=GradientSpec(
                        kind="linear",
                        angle_deg=90.0 if is_landscape else 180.0,
                        stops=["rgba(14,14,13,0.92)", "rgba(14,14,13,0.0)"]
                        if is_landscape
                        else ["rgba(14,14,13,0.0)", "rgba(14,14,13,0.88)"],
                    ),
                )
            )
            z += 1

            # Keep lower-third copy strictly below detected portrait face boxes!
            face_rects = map_face_boxes_to_canvas(full_rect, photo_asset.face_boxes_normalized, padding_ratio=0.15)
            max_face_bottom = max((r.bottom for r in face_rects), default=core.y)
            safe_text_top = max(core.y + core.height * 0.48, max_face_bottom + 24.0)
            if safe_text_top > core.bottom - 180.0:
                safe_text_top = max(core.y + core.height * 0.45, core.bottom - 340.0)

            text_box = (
                Rect(x=core.x, y=core.y + 24.0, width=core.width * 0.50, height=core.height - 48.0)
                if is_landscape
                else Rect(x=core.x, y=safe_text_top, width=core.width, height=core.bottom - safe_text_top)
            )
            primary_hex = "#FAFAF7"
            secondary_hex = "#E5E0D5"
        else:
            layers.append(
                ShapeLayer(
                    layer_id=f"lyr_ambient_halo_{z}",
                    z_index=z,
                    shape="circle",
                    position=PositionPx(x=round(w * 0.14, 1), y=round(h * 0.12, 1)),
                    dimensions=DimensionsPx(width=round(min(w, h) * 0.72, 1), height=round(min(w, h) * 0.72, 1)),
                    alignment="center",
                    opacity=0.18,
                    fill=spec.colors.accent_hex,
                    border_radius_px=9999,
                )
            )
            z += 1
            text_box = Rect(x=core.x + 20.0, y=core.y + 20.0, width=core.width - 40.0, height=core.height - 40.0)
            primary_hex = spec.colors.text_primary_hex
            secondary_hex = spec.colors.text_secondary_hex

        txt_layers, fit_ok, font_ok = _stack_typography_in_box(
            box=text_box,
            spec=spec,
            fonts_dir=fonts_dir,
            locked_segments=locked_segments,
            z_start=z,
            vertical_align="center" if (is_landscape or not has_photo) else "bottom",
            text_align_override="left" if is_landscape else "center",
            primary_color_override=primary_hex,
            secondary_color_override=secondary_hex,
            add_rule_above_headline=True,
        )
        layers.extend(txt_layers)
        return layers, family, fit_ok, font_ok

    # 6. SWISS EDITORIAL GRID (default clean editorial frame)
    layers.append(
        FrameLayer(
            layer_id=f"lyr_swiss_frame_{z}",
            z_index=z,
            shape="rectangle",
            position=PositionPx(x=36.0, y=36.0),
            dimensions=DimensionsPx(width=w - 72.0, height=h - 72.0),
            alignment="center",
            opacity=0.30,
            stroke=StrokeSpec(color=spec.colors.text_secondary_hex, width_px=2.0),
        )
    )
    z += 1

    if has_photo and photo_asset is not None:
        if is_landscape:
            img_w = round(core.width * 0.45, 1)
            img_h = round(core.height, 1)
            img_x = round(core.right - img_w, 1)
            img_y = round(core.y, 1)
            text_box = Rect(x=core.x, y=core.y + 12.0, width=core.width - img_w - 48.0, height=core.height - 24.0)
            v_align = "center"
        else:
            tall_story = core.height > core.width * 1.15
            img_w = core.width
            img_h = round(core.height * (0.54 if tall_story else 0.44), 1)
            img_x = core.x
            img_y = core.y
            text_box = Rect(
                x=core.x,
                y=img_y + img_h + 28.0,
                width=core.width,
                height=max(140.0, core.bottom - (img_y + img_h + 28.0)),
            )
            v_align = "center"

        layers.append(
            ImageLayer(
                layer_id=f"lyr_editorial_photo_{z}",
                z_index=z,
                asset_id=photo_asset.asset_id,
                image_url=_resolve_photo_url(photo_asset, treatment, img_w, img_h),
                position=PositionPx(x=img_x, y=img_y),
                dimensions=DimensionsPx(width=img_w, height=img_h),
                alignment="center",
                crop=CropSpec(mode="face_safe_cover", focal_point=focal_point_from_asset()),
                mask=MaskSpec(shape="rounded", border_radius_px=12),
                treatment=treatment,
                content_lock=LayerContentLock(locked=spec.face_preservation_required, reason="face_preservation"),
            )
        )
        z += 1
    else:
        text_box = Rect(x=core.x + 12.0, y=core.y + 12.0, width=core.width - 24.0, height=core.height - 24.0)
        v_align = "center"

    txt_layers, fit_ok, font_ok = _stack_typography_in_box(
        box=text_box,
        spec=spec,
        fonts_dir=fonts_dir,
        locked_segments=locked_segments,
        z_start=z,
        vertical_align=v_align,
        text_align_override="left",
        headline_scale_factor=1.12 if (not is_landscape and core.height > core.width * 1.15) else 1.0,
        add_rule_above_headline=True,
    )
    layers.extend(txt_layers)
    return layers, family, fit_ok, font_ok


def deterministic_doc_id(request_id: str, index: int) -> str:
    digest = hashlib.sha1(f"{request_id}:{index}".encode("utf-8")).hexdigest()[:12]
    return f"doc_{digest}"
