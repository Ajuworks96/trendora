from __future__ import annotations

import uuid
from typing import Optional

from app.core.config import Settings
from app.engines.composition.asset_ingest import StoredAssetMeta, load_asset_meta
from app.engines.director.director import direct_creatives
from app.engines.intent.service import understand_intent
from app.engines.layout.constraints import verify_document_geometry
from app.engines.layout.families import build_layers_for_specification, deterministic_doc_id
from app.schemas.creative import CreativeBrief, CreativeSpecification, IntelligenceAnalyzeRequest
from app.schemas.document import (
    CanvasBackground,
    CanvasSpec,
    ComposeRequest,
    ComposeResponse,
    CreativeDocument,
    DocumentAssetRef,
    DocumentLanguage,
    DocumentSafeArea,
    DocumentStyleConfig,
    ExportCapabilities,
    FontPairingConfig,
    GridCropBoxPx,
    ImageLayer,
    StylePaletteConfig,
)
from app.services.catalog import get_style_by_id, load_output_formats
from app.services.storage import LocalStorageProvider


def _apply_make_it_mine_direction(
    specs: list[CreativeSpecification],
    ref_meta: StoredAssetMeta,
) -> list[CreativeSpecification]:
    """Adapt palette & layout inspiration from reference CV analysis onto original specs."""
    ref = ref_meta.reference_analysis
    if ref is None:
        return specs

    updated: list[CreativeSpecification] = []
    for spec in specs:
        # Preserve variety across 3 variations: Variation 1 adapts exact reference polarity,
        # Variation 2 adapts reference suggested composition, Variation 3 blends accent highlights.
        new_colors = spec.colors.model_copy()
        new_hierarchy = spec.hierarchy.model_copy()
        if spec.variation_index == 1:
            new_colors.palette_name = f"Reference Inspired ({ref.brightness_polarity})"
            new_colors.background_hex = ref.recommended_background_hex
            new_colors.surface_hex = ref.recommended_surface_hex
            new_colors.text_primary_hex = ref.recommended_text_primary_hex
            new_colors.text_secondary_hex = ref.recommended_text_secondary_hex
            new_colors.accent_hex = ref.recommended_accent_hex
            new_colors.polarity = ref.brightness_polarity
        elif spec.variation_index == 2:
            new_hierarchy.composition_type = ref.suggested_composition
            new_colors.accent_hex = ref.recommended_accent_hex
        else:
            new_colors.accent_hex = ref.recommended_accent_hex

        updated.append(
            spec.model_copy(
                update={
                    "colors": new_colors,
                    "hierarchy": new_hierarchy,
                    "design_rationale": (
                        f"{spec.design_rationale} Palette & structure guided heuristically "
                        f"by uploaded reference ({ref.dominant_visual_zone} visual weight)."
                    ),
                }
            )
        )
    return updated


def compose_creative_suite(
    *,
    req: ComposeRequest,
    settings: Settings,
    provider_override: Optional[str] = None,
) -> ComposeResponse:
    """Run full M03 pipeline: Engine 01 -> 02 -> 04 -> 03 + 05 -> 3 CreativeDocuments v1.0.0."""
    storage = LocalStorageProvider(settings.storage_path)
    photo_meta = load_asset_meta(req.photo_asset_id, storage) if req.photo_asset_id else None
    ref_meta = load_asset_meta(req.reference_asset_id, storage) if req.reference_asset_id else None

    intel_req = IntelligenceAnalyzeRequest(
        prompt=req.prompt,
        format_key=req.format_key,
        style_id=req.style_id,
        exact_text=req.exact_text,
        text_lock=req.text_lock,
        has_user_photo=req.has_user_photo or (photo_meta is not None),
        has_reference_design=req.has_reference_design or (ref_meta is not None),
        preserve_face=req.preserve_face,
    )
    brief: CreativeBrief
    brief, active_provider = understand_intent(
        intel_req,
        provider_override=provider_override,  # type: ignore[arg-type]
    )

    if brief.safety_blocked:
        raise ValueError(brief.safety_reason or "Request blocked by creative safety guardrails.")

    applied_style = get_style_by_id(str(settings.styles_path), req.style_id, brief.category)
    formats_catalog = load_output_formats(str(settings.schemas_path))
    format_spec = next(
        (fmt for fmt in formats_catalog.formats if fmt.key == brief.output_format),
        formats_catalog.formats[0],
    )

    specs = direct_creatives(brief)
    if ref_meta is not None:
        specs = _apply_make_it_mine_direction(specs, ref_meta)

    request_id = f"req_{uuid.uuid4().hex[:16]}"
    documents: list[CreativeDocument] = []

    for spec in specs:
        layers, comp_family, fit_ok, fonts_ok = build_layers_for_specification(
            spec=spec,
            hierarchy=spec.hierarchy,
            format_spec=format_spec,
            style=applied_style,
            photo_asset=photo_meta,
            fonts_dir=str(settings.fonts_path),
            locked_segments=brief.text_lock.locked_segments,
        )

        # Ensure full-bleed dark fallback background polarity when atmospheric photo uses light ink scrim
        bg_hex = spec.colors.background_hex
        if comp_family == "full_bleed_atmospheric" and photo_meta is not None:
            bg_hex = "#0E0E0D"

        canvas_bg = CanvasBackground(
            type="linear_gradient" if spec.variation_strategy == "visual_storyteller" else "solid",
            colors=[bg_hex, spec.colors.surface_hex]
            if spec.variation_strategy == "visual_storyteller"
            else [bg_hex],
            angle_deg=180.0,
        )

        grid_crop = (
            GridCropBoxPx(
                x=format_spec.safe_area.grid_crop_box.x,
                y=format_spec.safe_area.grid_crop_box.y,
                width=format_spec.safe_area.grid_crop_box.width,
                height=format_spec.safe_area.grid_crop_box.height,
            )
            if format_spec.safe_area.grid_crop_box is not None
            else None
        )

        asset_refs: list[DocumentAssetRef] = []
        if photo_meta is not None:
            asset_refs.append(
                DocumentAssetRef(
                    asset_id=photo_meta.asset_id,
                    role="subject_photo",
                    preserve_face=brief.face_preservation_required,
                    face_boxes_normalized=photo_meta.face_boxes_normalized,
                    original_width=photo_meta.width,
                    original_height=photo_meta.height,
                )
            )
        if ref_meta is not None:
            asset_refs.append(
                DocumentAssetRef(
                    asset_id=ref_meta.asset_id,
                    role="reference_design",
                    preserve_face=False,
                    face_boxes_normalized=[],
                    original_width=ref_meta.width,
                    original_height=ref_meta.height,
                )
            )

        has_raster_image = any(isinstance(lyr, ImageLayer) for lyr in layers)
        doc = CreativeDocument(
            schema_version="1.0.0",
            document_id=deterministic_doc_id(request_id, spec.variation_index),
            request_id=request_id,
            variation_index=spec.variation_index,
            variation_strategy=spec.variation_strategy,
            design_rationale=spec.design_rationale,
            canvas=CanvasSpec(
                format_key=format_spec.key,  # type: ignore[arg-type]
                width=format_spec.width,
                height=format_spec.height,
                unit="px",
                background=canvas_bg,
                safe_area=DocumentSafeArea(
                    top=format_spec.safe_area.top,
                    right=format_spec.safe_area.right,
                    bottom=format_spec.safe_area.bottom,
                    left=format_spec.safe_area.left,
                    grid_crop_box=grid_crop,
                ),
            ),
            design_category=spec.category,
            language=DocumentLanguage(
                primary=brief.language,
                scripts_detected=brief.scripts_detected,
                is_code_mixed=brief.language in ("mixed", "manglish")
                or len(brief.scripts_detected) > 1,
            ),
            style_config=DocumentStyleConfig(
                style_id=applied_style.style_id,
                composition_family=comp_family,
                palette=StylePaletteConfig(
                    primary_bg=spec.colors.background_hex,
                    surface=spec.colors.surface_hex,
                    text_primary=spec.colors.text_primary_hex,
                    text_secondary=spec.colors.text_secondary_hex,
                    accent=spec.colors.accent_hex,
                ),
                font_pairing=FontPairingConfig(
                    display=spec.typography.display_font,
                    body=spec.typography.body_font,
                    latin_fallback=spec.typography.latin_companion,
                ),
            ),
            assets=asset_refs,
            layers=layers,
            export_capabilities=ExportCapabilities(
                png=False,
                jpeg=False,
                svg=False if has_raster_image else True,
                svg_disabled_reason=(
                    "Contains raster photograph layer; vector-only SVG disabled."
                    if has_raster_image
                    else None
                ),
                milestone_status="Milestone 03 document composed; PNG/JPEG render activates in Milestone 04.",
            ),
        )

        validation = verify_document_geometry(
            doc=doc,
            locked_segments=brief.text_lock.locked_segments,
            fonts_verified=fonts_ok,
            all_text_fit=fit_ok,
        )
        documents.append(doc.model_copy(update={"validation_results": validation}))

    return ComposeResponse(
        request_id=request_id,
        brief=brief,
        variations=specs,
        documents=documents,
        applied_style=applied_style,
        reference_analysis=ref_meta.reference_analysis if ref_meta else None,
        requested_provider=settings.llm_provider,
        active_provider=active_provider,
        persisted_to_db=False,
    )
