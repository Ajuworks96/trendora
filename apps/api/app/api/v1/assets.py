from __future__ import annotations

import base64
from email.parser import BytesParser
from email.policy import default
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query, Request, status
from fastapi.responses import FileResponse

from app.core.config import get_settings
from app.core.rate_limit import enforce_rate_limit
from app.engines.composition.asset_ingest import (
    AssetValidationError,
    delete_asset,
    ingest_asset,
    resolve_composed_asset_path,
)
from app.schemas.document import AssetUploadResponse
from app.services.storage import LocalStorageProvider

router = APIRouter(prefix="/assets", tags=["assets"])


def _extract_upload_payload(
    *,
    content_type: str,
    raw_body: bytes,
) -> tuple[bytes, Literal["user_photo", "reference_design"]]:
    ct_lower = content_type.lower()
    asset_type: Literal["user_photo", "reference_design"] = "user_photo"

    if "multipart/form-data" in ct_lower:
        header_block = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode(
            "latin-1", errors="ignore"
        )
        msg = BytesParser(policy=default).parsebytes(header_block + raw_body)
        file_bytes: Optional[bytes] = None
        for part in msg.iter_parts():
            field_name = part.get_param("name", header="content-disposition")
            if field_name == "asset_type":
                val = part.get_content()
                if isinstance(val, str) and val.strip() in ("user_photo", "reference_design"):
                    asset_type = val.strip()  # type: ignore[assignment]
            elif field_name == "file":
                payload = part.get_payload(decode=True)
                if isinstance(payload, (bytes, bytearray)):
                    file_bytes = bytes(payload)
        if file_bytes is None:
            raise AssetValidationError("missing_file", "Multipart payload must contain a 'file' field.")
        return file_bytes, asset_type

    if "application/json" in ct_lower:
        import json

        try:
            body_json = json.loads(raw_body.decode("utf-8"))
        except Exception as exc:
            raise AssetValidationError("invalid_json", "Invalid JSON upload payload.") from exc
        if body_json.get("asset_type") in ("user_photo", "reference_design"):
            asset_type = body_json["asset_type"]
        data_url = body_json.get("data_url", "")
        if not isinstance(data_url, str) or "base64," not in data_url:
            raise AssetValidationError("missing_data_url", "Expected base64 image data_url field.")
        encoded = data_url.split("base64,", 1)[1]
        try:
            return base64.b64decode(encoded, validate=True), asset_type
        except Exception as exc:
            raise AssetValidationError("invalid_base64", "Invalid base64 image encoding.") from exc

    raise AssetValidationError(
        "unsupported_request_encoding",
        "Use multipart/form-data or application/json base64 upload.",
        status_code=415,
    )


@router.post("/upload", response_model=AssetUploadResponse)
async def upload_asset(request: Request) -> AssetUploadResponse:
    """Securely ingest a user photo or reference design (magic-byte verified, EXIF stripped)."""
    settings = get_settings()
    enforce_rate_limit(request, scope="upload", daily_limit=max(30, settings.daily_gen_limit_per_ip * 2))
    max_body_bytes = settings.max_upload_mb * 1024 * 1024 + 512 * 1024
    raw_body = await request.body()
    if len(raw_body) > max_body_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={
                "code": "file_too_large",
                "message": f"Uploaded request exceeds {settings.max_upload_mb} MB limit.",
            },
        )

    try:
        file_bytes, asset_type = _extract_upload_payload(
            content_type=request.headers.get("content-type", ""),
            raw_body=raw_body,
        )
        storage = LocalStorageProvider(settings.storage_path)
        return ingest_asset(
            raw_bytes=file_bytes,
            asset_type=asset_type,
            storage=storage,
            settings=settings,
        )
    except AssetValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc


@router.get("/{asset_id}/file")
def get_asset_file(
    asset_id: str,
    preset: Optional[str] = Query(default=None),
    w: Optional[int] = Query(default=None, ge=100, le=2000),
    h: Optional[int] = Query(default=None, ge=100, le=2000),
) -> FileResponse:
    """Serve sanitized original or non-generatively cropped/graded composed asset."""
    settings = get_settings()
    storage = LocalStorageProvider(settings.storage_path)
    try:
        path, media_type = resolve_composed_asset_path(
            asset_id=asset_id,
            storage=storage,
            preset=preset,
            w=w,
            h=h,
        )
    except AssetValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    return FileResponse(
        path=path,
        media_type=media_type,
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.delete("/{asset_id}")
def remove_asset(asset_id: str) -> dict[str, object]:
    """Delete an uploaded photograph and all derived optical previews from storage."""
    settings = get_settings()
    storage = LocalStorageProvider(settings.storage_path)
    try:
        deleted = delete_asset(asset_id, storage)
    except AssetValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "asset_not_found", "message": "Uploaded asset was not found."},
        )
    return {"deleted": True, "asset_id": asset_id}
