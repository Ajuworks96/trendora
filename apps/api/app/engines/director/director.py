from __future__ import annotations

from app.engines.director.copy_bank import compose_copy_for_variation
from app.engines.director.palettes_and_type import select_colors, select_typography
from app.schemas.creative import (
    CreativeBrief,
    CreativeSpecification,
    HierarchyPlan,
    VariationStrategy,
)


def _build_hierarchy(brief: CreativeBrief, strategy: VariationStrategy) -> HierarchyPlan:
    has_visual = brief.has_user_photo or brief.category in (
        "magazine_cover",
        "cinematic",
        "retro_film",
        "romantic",
        "birthday",
        "travel",
        "fashion",
        "product_advertising",
        "personal_branding",
    )

    if strategy == "editorial_clarity":
        return HierarchyPlan(
            primary_focal_point="subject_photo" if brief.has_user_photo else "headline_typography",
            composition_type="swiss_editorial_grid" if not brief.category == "retro_film" else "polaroid_scrapbook",
            negative_space_target_pct=42,
            image_placement="top_framed" if has_visual else "none",
            visual_balance="editorial_top_heavy",
            brand_positioning="Refined editorial clarity with generous breathing room",
        )

    if strategy == "visual_storyteller":
        comp_type = (
            "arched_portrait_frame"
            if brief.category in ("romantic", "birthday") and brief.has_user_photo
            else "letterbox_cinema"
            if brief.category == "cinematic"
            else "full_bleed_atmospheric"
        )
        placement = "arched_center" if comp_type == "arched_portrait_frame" else "full_bleed" if has_visual else "center_inset"
        return HierarchyPlan(
            primary_focal_point="subject_photo" if has_visual else "headline_typography",
            composition_type=comp_type,
            negative_space_target_pct=28,
            image_placement=placement,
            visual_balance="bottom_anchored",
            brand_positioning="Atmospheric story composition protecting typography legibility via gradient scrim",
        )

    # bold_poster
    return HierarchyPlan(
        primary_focal_point="split_frame" if brief.has_user_photo else "headline_typography",
        composition_type="asymmetric_split_panel" if has_visual else "swiss_editorial_grid",
        negative_space_target_pct=30,
        image_placement="split_right" if has_visual else "none",
        visual_balance="asymmetric_tension",
        brand_positioning="High-impact poster hierarchy with clear contrast block and callout",
    )


def _rationale_for(brief: CreativeBrief, strategy: VariationStrategy) -> str:
    if strategy == "editorial_clarity":
        return (
            f"Editorial grid balancing {brief.category.replace('_', ' ')} mood with generous "
            "whitespace, restrained framing, and structured serif/display hierarchy."
        )
    if strategy == "visual_storyteller":
        return (
            "Atmosphere-first composition anchoring emotion and portrait focus with a "
            "luminance-stabilized lower third for crisp legibility."
        )
    return (
        "Bold asymmetric poster treatment pairing expressive scale contrast and saturated "
        "accent geometry for immediate feed scroll-stop."
    )


def direct_creatives(brief: CreativeBrief) -> list[CreativeSpecification]:
    """Engine 02: Generate 3 genuinely distinct CreativeSpecifications from a CreativeBrief."""
    strategies: list[VariationStrategy] = [
        "editorial_clarity",
        "visual_storyteller",
        "bold_poster",
    ]
    specs: list[CreativeSpecification] = []

    for idx, strategy in enumerate(strategies, start=1):
        typography = select_typography(brief, strategy)
        colors = select_colors(brief, strategy)
        hierarchy = _build_hierarchy(brief, strategy)
        copy = compose_copy_for_variation(brief, strategy)

        specs.append(
            CreativeSpecification(
                variation_index=idx,  # type: ignore[arg-type]
                variation_strategy=strategy,
                design_rationale=_rationale_for(brief, strategy),
                category=brief.category,
                output_format=brief.output_format,
                language=brief.language,
                typography=typography,
                colors=colors,
                hierarchy=hierarchy,
                copy=copy,
                face_preservation_required=brief.face_preservation_required,
            )
        )

    return specs
