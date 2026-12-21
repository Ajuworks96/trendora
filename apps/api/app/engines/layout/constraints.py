from __future__ import annotations

from dataclasses import dataclass

from app.engines.intent.text_lock import verify_locked_segments_in_texts
from app.schemas.document import (
    CreativeDocument,
    DocumentValidationChecks,
    DocumentValidationResults,
    ImageLayer,
    NormalizedBox,
    TextLayer,
)
from app.schemas.system import OutputFormatSpec


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    width: float
    height: float

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    def expanded(self, ratio: float) -> "Rect":
        dx = self.width * ratio
        dy = self.height * ratio
        return Rect(
            x=self.x - dx,
            y=self.y - dy,
            width=self.width + 2.0 * dx,
            height=self.height + 2.0 * dy,
        )

    def intersects(self, other: "Rect", tolerance: float = 1.0) -> bool:
        return not (
            self.right <= other.x + tolerance
            or other.right <= self.x + tolerance
            or self.bottom <= other.y + tolerance
            or other.bottom <= self.y + tolerance
        )

    def contains(self, other: "Rect", tolerance: float = 1.5) -> bool:
        return (
            other.x >= self.x - tolerance
            and other.y >= self.y - tolerance
            and other.right <= self.right + tolerance
            and other.bottom <= self.bottom + tolerance
        )


def get_core_safe_bounds(format_spec: OutputFormatSpec) -> Rect:
    """Return usable pixel box within platform safe margins (and reel grid crop when applicable)."""
    safe = format_spec.safe_area
    top = float(safe.top)
    bottom = float(format_spec.height - safe.bottom)
    left = float(safe.left)
    right = float(format_spec.width - safe.right)

    # Reel Covers require critical text/face within center 1080x1080 grid preview (y: 420..1500)
    if format_spec.key == "reel_cover" and safe.grid_crop_box is not None:
        crop = safe.grid_crop_box
        top = max(top, float(crop.y + 44))
        bottom = min(bottom, float(crop.y + crop.height - 44))

    return Rect(x=left, y=top, width=max(120.0, right - left), height=max(120.0, bottom - top))


def map_face_boxes_to_canvas(
    image_rect: Rect,
    face_boxes: list[NormalizedBox],
    padding_ratio: float = 0.15,
) -> list[Rect]:
    """Project normalized face boxes onto canvas space with protective padding."""
    mapped: list[Rect] = []
    for box in face_boxes:
        raw = Rect(
            x=image_rect.x + box.x * image_rect.width,
            y=image_rect.y + box.y * image_rect.height,
            width=box.width * image_rect.width,
            height=box.height * image_rect.height,
        )
        mapped.append(raw.expanded(padding_ratio))
    return mapped


def verify_document_geometry(
    doc: CreativeDocument,
    locked_segments: list[str],
    fonts_verified: bool,
    all_text_fit: bool,
) -> DocumentValidationResults:
    """Deterministically verify boundaries, overlaps, Reel crop, face safety, and Text-Lock."""
    safe_area = doc.canvas.safe_area
    safe_rect = Rect(
        x=float(safe_area.left),
        y=float(safe_area.top),
        width=float(doc.canvas.width - safe_area.left - safe_area.right),
        height=float(doc.canvas.height - safe_area.top - safe_area.bottom),
    )

    text_layers = [lyr for lyr in doc.layers if isinstance(lyr, TextLayer)]
    image_layers = [lyr for lyr in doc.layers if isinstance(lyr, ImageLayer)]

    safe_compliant = True
    reel_grid_verified = True
    no_overlaps = True
    face_avoidance_ok = True
    warnings: list[str] = []

    text_rects: list[tuple[TextLayer, Rect]] = []
    for layer in text_layers:
        rect = Rect(
            x=layer.position.x,
            y=layer.position.y,
            width=layer.dimensions.width,
            height=layer.dimensions.height,
        )
        text_rects.append((layer, rect))
        if not safe_rect.contains(rect):
            safe_compliant = False
            warnings.append(f"Layer {layer.layer_id} extends outside platform safe area.")

        if doc.canvas.format_key == "reel_cover" and safe_area.grid_crop_box is not None:
            grid = safe_area.grid_crop_box
            grid_rect = Rect(
                x=float(grid.x),
                y=float(grid.y),
                width=float(grid.width),
                height=float(grid.height),
            )
            if layer.role in ("headline", "supporting_text") and not grid_rect.contains(rect):
                reel_grid_verified = False
                warnings.append(f"Reel cover layer {layer.layer_id} falls outside 1080x1080 center grid.")

    for idx, (layer_a, rect_a) in enumerate(text_rects):
        for layer_b, rect_b in text_rects[idx + 1 :]:
            if rect_a.intersects(rect_b):
                no_overlaps = False
                warnings.append(f"Text layers {layer_a.layer_id} and {layer_b.layer_id} overlap.")

    # Check face-avoidance constraint for primary headline/body when face boxes exist
    protected_faces: list[Rect] = []
    for asset_ref in doc.assets:
        if asset_ref.preserve_face and asset_ref.face_boxes_normalized and image_layers:
            primary_img = image_layers[0]
            img_rect = Rect(
                x=primary_img.position.x,
                y=primary_img.position.y,
                width=primary_img.dimensions.width,
                height=primary_img.dimensions.height,
            )
            protected_faces.extend(
                map_face_boxes_to_canvas(img_rect, asset_ref.face_boxes_normalized, padding_ratio=0.15)
            )

    for layer, rect in text_rects:
        if layer.role in ("headline", "supporting_text"):
            for face_rect in protected_faces:
                if rect.intersects(face_rect, tolerance=0.0):
                    face_avoidance_ok = False
                    warnings.append(f"Text layer {layer.layer_id} intersects protected face zone.")

    text_strings = [lyr.text for lyr in text_layers]
    text_lock_ok = verify_locked_segments_in_texts(locked_segments, text_strings)
    if not text_lock_ok:
        warnings.append("One or more Text-Lock segments missing from generated text layers.")

    if not all_text_fit:
        warnings.append("Long text reached minimum legible font floor in layout bounds.")

    checks = DocumentValidationChecks(
        schema_valid=True,
        safe_area_compliant=safe_compliant,
        no_text_group_overlaps=no_overlaps,
        text_lock_verified=text_lock_ok,
        face_avoidance_verified=face_avoidance_ok,
        reel_grid_crop_verified=reel_grid_verified,
        fonts_verified=fonts_verified,
        estimated_text_fit=all_text_fit,
    )
    passed = (
        safe_compliant
        and no_overlaps
        and text_lock_ok
        and face_avoidance_ok
        and reel_grid_verified
        and fonts_verified
    )

    return DocumentValidationResults(
        passed=passed,
        stage="layout_engine_m3",
        checks=checks,
        warnings=warnings,
    )
