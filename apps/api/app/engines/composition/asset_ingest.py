from __future__ import annotations

import hashlib
import json
import uuid
from io import BytesIO
from pathlib import Path
from typing import Literal, Optional

from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel

from app.core.config import Settings
from app.engines.composition.grading import DEFAULT_TREATMENT_BY_PRESET, render_composed_image
from app.engines.composition.reference_analyzer import HeuristicVisionProvider
from app.schemas.document import AssetUploadResponse, NormalizedBox, ReferenceAnalysisResult
from app.services.storage import LocalStorageProvider

ALLOWED_FORMAT_TO_MIME: dict[str, tuple[str, str]] = {
    "JPEG": ("image/jpeg", "jpg"),
    "PNG": ("image/png", "png"),
    "WEBP": ("image/webp", "webp"),
}


class AssetValidationError(ValueError):
    """Raised when an uploaded binary fails format, dimension, or security checks."""

    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


class StoredAssetMeta(BaseModel):
    asset_id: str
    asset_type: Literal["user_photo", "reference_design"]
    mime_type: str
    file_ext: str
    storage_key: str
    width: int
    height: int
    byte_size: int
    sha256: str
    face_boxes_normalized: list[NormalizedBox] = []
    low_resolution_warning: bool = False
    reference_analysis: Optional[ReferenceAnalysisResult] = None


def _estimate_heuristic_subject_box(width: int, height: int) -> list[NormalizedBox]:
    """Reserve a conservative upper-center subject zone for portrait photographs."""
    aspect = width / max(1, height)
    if 0.5 <= aspect <= 1.15:
        return [
            NormalizedBox(
                x=0.28,
                y=0.14,
                width=0.44,
                height=0.34,
                confidence=0.65,
                source="heuristic_portrait",
            )
        ]
    return []


def ingest_asset(
    *,
    raw_bytes: bytes,
    asset_type: Literal["user_photo", "reference_design"],
    storage: LocalStorageProvider,
    settings: Settings,
) -> AssetUploadResponse:
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if not raw_bytes:
        raise AssetValidationError("empty_file", "Uploaded file is empty.")
    if len(raw_bytes) > max_bytes:
        raise AssetValidationError(
            "file_too_large",
            f"Uploaded image exceeds the {settings.max_upload_mb} MB limit.",
            status_code=413,
        )

    head = raw_bytes[:512].lstrip().lower()
    if head.startswith(b"<svg") or head.startswith(b"<?xml") or head.startswith(b"<!doctype") or head.startswith(b"<html"):
        raise AssetValidationError(
            "unsupported_media_type",
            "Active markup documents (SVG/HTML) are blocked. Upload PNG, JPEG, or WebP raster photos.",
            status_code=415,
        )

    Image.MAX_IMAGE_PIXELS = settings.max_image_pixels
    try:
        with Image.open(BytesIO(raw_bytes)) as probe:
            img_format = (probe.format or "").upper()
            probe.verify()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exc:
        raise AssetValidationError(
            "invalid_image",
            "Uploaded content could not be verified as a valid PNG, JPEG, or WebP image.",
            status_code=415,
        ) from exc

    if img_format not in ALLOWED_FORMAT_TO_MIME:
        raise AssetValidationError(
            "unsupported_media_type",
            "Only verified PNG, JPEG, and WebP photographs are supported.",
            status_code=415,
        )

    mime_type, ext = ALLOWED_FORMAT_TO_MIME[img_format]

    with Image.open(BytesIO(raw_bytes)) as img:
        normalized = ImageOps.exif_transpose(img)
        if normalized.width * normalized.height > settings.max_image_pixels:
            raise AssetValidationError(
                "image_dimensions_exceeded",
                "Image pixel count exceeds the configured limit.",
                status_code=413,
            )

        out_buf = BytesIO()
        if ext == "png":
            cleaned = normalized.convert("RGBA" if "A" in normalized.getbands() else "RGB")
            cleaned.save(out_buf, format="PNG", optimize=True)
        elif ext == "webp":
            cleaned = normalized.convert("RGBA" if "A" in normalized.getbands() else "RGB")
            cleaned.save(out_buf, format="WEBP", quality=92)
        else:
            cleaned = normalized.convert("RGB")
            cleaned.save(out_buf, format="JPEG", quality=94, optimize=True)

        sanitized_bytes = out_buf.getvalue()
        final_w, final_h = cleaned.width, cleaned.height

    asset_id = str(uuid.uuid4())
    storage.ensure_directories()
    rel_key = f"uploads/{asset_id}.{ext}"
    file_path = storage.resolve_safe_path(rel_key)
    file_path.write_bytes(sanitized_bytes)

    sha256_hex = hashlib.sha256(sanitized_bytes).hexdigest()
    face_boxes = _estimate_heuristic_subject_box(final_w, final_h) if asset_type == "user_photo" else []
    low_res = final_w < 720 or final_h < 720

    ref_analysis: Optional[ReferenceAnalysisResult] = None
    if asset_type == "reference_design":
        ref_analysis = HeuristicVisionProvider().analyze_reference(sanitized_bytes)

    meta = StoredAssetMeta(
        asset_id=asset_id,
        asset_type=asset_type,
        mime_type=mime_type,
        file_ext=ext,
        storage_key=rel_key,
        width=final_w,
        height=final_h,
        byte_size=len(sanitized_bytes),
        sha256=sha256_hex,
        face_boxes_normalized=face_boxes,
        low_resolution_warning=low_res,
        reference_analysis=ref_analysis,
    )
    meta_path = storage.resolve_safe_path(f"uploads/{asset_id}.meta.json")
    meta_path.write_text(meta.model_dump_json(indent=2), encoding="utf-8")

    return AssetUploadResponse(
        asset_id=asset_id,
        asset_type=asset_type,
        mime_type=mime_type,
        width=final_w,
        height=final_h,
        byte_size=len(sanitized_bytes),
        sha256=sha256_hex,
        preview_url=f"/api/v1/assets/{asset_id}/file",
        exif_stripped=True,
        consent_for_training=False,
        face_boxes_normalized=face_boxes,
        low_resolution_warning=low_res,
        reference_analysis=ref_analysis,
    )


def _validate_uuid(asset_id: str) -> str:
    try:
        return str(uuid.UUID(asset_id))
    except ValueError as exc:
        raise AssetValidationError("invalid_asset_id", "Invalid asset identifier format.") from exc


def load_asset_meta(asset_id: str, storage: LocalStorageProvider) -> Optional[StoredAssetMeta]:
    valid_id = _validate_uuid(asset_id)
    meta_path = storage.resolve_safe_path(f"uploads/{valid_id}.meta.json")
    if not meta_path.is_file():
        return None
    raw = json.loads(meta_path.read_text(encoding="utf-8"))
    return StoredAssetMeta.model_validate(raw)


def resolve_composed_asset_path(
    *,
    asset_id: str,
    storage: LocalStorageProvider,
    preset: Optional[str] = None,
    w: Optional[int] = None,
    h: Optional[int] = None,
) -> tuple[Path, str]:
    meta = load_asset_meta(asset_id, storage)
    if meta is None:
        raise AssetValidationError("asset_not_found", "Requested asset does not exist.", status_code=404)

    src_path = storage.resolve_safe_path(meta.storage_key)
    if not src_path.is_file():
        raise AssetValidationError("asset_not_found", "Asset payload file not found.", status_code=404)

    if not preset or preset not in DEFAULT_TREATMENT_BY_PRESET or not w or not h:
        return src_path, meta.mime_type

    clamped_w = max(200, min(1920, int(w)))
    clamped_h = max(200, min(1920, int(h)))
    dest_path = storage.resolve_safe_path(
        f"composed/{meta.asset_id}_{preset}_{clamped_w}x{clamped_h}.jpg"
    )
    render_composed_image(
        source_path=src_path,
        dest_path=dest_path,
        target_w=clamped_w,
        target_h=clamped_h,
        treatment=DEFAULT_TREATMENT_BY_PRESET[preset],
        face_boxes=meta.face_boxes_normalized,
    )
    return dest_path, "image/jpeg"


def delete_asset(asset_id: str, storage: LocalStorageProvider) -> bool:
    meta = load_asset_meta(asset_id, storage)
    if meta is None:
        return False

    storage.resolve_safe_path(meta.storage_key).unlink(missing_ok=True)
    storage.resolve_safe_path(f"uploads/{meta.asset_id}.meta.json").unlink(missing_ok=True)
    composed_dir = storage.root_dir / "composed"
    if composed_dir.is_dir():
        for item in composed_dir.glob(f"{meta.asset_id}_*.jpg"):
            item.unlink(missing_ok=True)
    return True
