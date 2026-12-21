from __future__ import annotations

import hashlib
import uuid

from fastapi import APIRouter, HTTPException, Query, Request, status
from fastapi.responses import FileResponse

from app.core.config import get_settings
from app.core.rate_limit import enforce_rate_limit
from app.db.models import CreativeDocumentModel, CreativeRequestModel, CuratedStyleModel, SessionModel
from app.db.session import get_session_factory
from app.engines.composition.asset_ingest import AssetValidationError
from app.engines.export.renderer import render_inspect_and_export, resolve_export_file
from app.engines.export.svg_exporter import SvgExportNotSupportedError
from app.engines.layout.composer import compose_creative_suite
from app.engines.layout.constraints import verify_document_geometry
from app.schemas.document import (
    ComposeRequest,
    ComposeResponse,
    CreativeDocument,
    DocumentValidationResults,
    ExportRequest,
    ExportResponse,
    parse_creative_document,
)
from app.services.storage import LocalStorageProvider

router = APIRouter(prefix="/creatives", tags=["creatives"])


def _persist_compose_best_effort(res: ComposeResponse, session_header: str) -> bool:
    """Persist request + 3 CreativeDocuments to PostgreSQL when database is reachable."""
    session_hash = hashlib.sha256((session_header or "anonymous-studio").encode("utf-8")).hexdigest()
    db = get_session_factory()()
    try:
        sess = db.query(SessionModel).filter(SessionModel.session_token_hash == session_hash).first()
        if sess is None:
            sess = SessionModel(session_token_hash=session_hash)
            db.add(sess)
            db.flush()

        style_row = db.get(CuratedStyleModel, res.applied_style.style_id)
        if style_row is None:
            style_row = CuratedStyleModel(
                id=res.applied_style.style_id,
                name=res.applied_style.name,
                category=res.applied_style.category,
                rules_json=res.applied_style.model_dump(mode="json"),
                is_active=True,
            )
            db.add(style_row)
            db.flush()

        req_row = CreativeRequestModel(
            id=uuid.uuid4(),
            session_id=sess.id,
            prompt_raw=res.brief.prompt_raw,
            detected_language=res.brief.language,
            target_format=res.brief.output_format,
            requested_style_id=style_row.id,
            text_lock_enabled=res.brief.text_lock.enabled,
            locked_segments=res.brief.text_lock.locked_segments,
            intelligence_mode=res.active_provider,
        )
        db.add(req_row)
        db.flush()

        for doc in res.documents:
            db.add(
                CreativeDocumentModel(
                    id=uuid.uuid4(),
                    request_id=req_row.id,
                    variation_index=doc.variation_index,
                    variation_strategy=doc.variation_strategy,
                    schema_version=doc.schema_version,
                    document_json=doc.model_dump(mode="json"),
                    validation_results=doc.validation_results.model_dump(mode="json"),
                    validation_passed=doc.validation_results.passed,
                )
            )
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False
    finally:
        db.close()


@router.post("/compose", response_model=ComposeResponse)
def compose_creatives(payload: ComposeRequest, request: Request) -> ComposeResponse:
    """Compose 3 renderer-independent CreativeDocument v1.0.0 variations (Engines 01-05)."""
    settings = get_settings()
    enforce_rate_limit(request, scope="compose", daily_limit=settings.daily_gen_limit_per_ip)
    try:
        result = compose_creative_suite(req=payload, settings=settings)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "safety_or_validation_blocked", "message": str(exc)},
        ) from exc

    session_token = request.headers.get("X-Session-Token", "")
    persisted = _persist_compose_best_effort(result, session_token)
    if persisted:
        return result.model_copy(update={"persisted_to_db": True})
    return result


@router.post("/validate-document", response_model=DocumentValidationResults)
def validate_creative_document_payload(raw_doc: dict[str, object]) -> DocumentValidationResults:
    """Parse and deterministically validate any CreativeDocument v1.0.0 JSON structure."""
    try:
        doc: CreativeDocument = parse_creative_document(raw_doc)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "invalid_creative_document", "message": str(exc)},
        ) from exc

    locked_strings: list[str] = []
    for lyr in doc.layers:
        if getattr(lyr, "content_lock", None) and lyr.content_lock.locked and lyr.content_lock.locked_string_nfc:
            locked_strings.append(lyr.content_lock.locked_string_nfc)

    return verify_document_geometry(
        doc=doc,
        locked_segments=locked_strings,
        fonts_verified=doc.validation_results.checks.fonts_verified,
        all_text_fit=doc.validation_results.checks.estimated_text_fit,
    )


@router.post("/export", response_model=ExportResponse)
def export_creative_document(payload: ExportRequest, request: Request) -> ExportResponse:
    """Validate via Engine 06 (Chromium DOM + pixel contrast) and export PNG/JPEG/SVG via Engine 07."""
    settings = get_settings()
    enforce_rate_limit(request, scope="export", daily_limit=settings.daily_gen_limit_per_ip)
    storage = LocalStorageProvider(settings.storage_path)

    locked: list[str] = list(payload.locked_segments)
    for lyr in payload.document.layers:
        if (
            getattr(lyr, "content_lock", None)
            and lyr.content_lock.locked
            and lyr.content_lock.locked_string_nfc
            and lyr.content_lock.locked_string_nfc not in locked
        ):
            locked.append(lyr.content_lock.locked_string_nfc)

    try:
        response, _ = render_inspect_and_export(
            doc=payload.document,
            export_format=payload.format,
            locked_segments=locked,
            settings=settings,
            storage=storage,
        )
        return response
    except SvgExportNotSupportedError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "svg_not_supported", "message": str(exc)},
        ) from exc
    except AssetValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc


@router.get("/exports/{export_id}/file")
def download_exported_file(
    export_id: str,
    inline: int = Query(default=0, ge=0, le=1),
) -> FileResponse:
    """Serve rendered PNG, JPEG, or SVG export with strict path validation."""
    settings = get_settings()
    storage = LocalStorageProvider(settings.storage_path)
    try:
        file_path, media_type, filename = resolve_export_file(export_id, storage)
    except AssetValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    disposition = "inline" if inline == 1 else "attachment"
    return FileResponse(
        path=file_path,
        media_type=media_type,
        headers={
            "Content-Disposition": f'{disposition}; filename="trendora-{filename}"',
            "Cache-Control": "private, max-age=3600",
        },
    )
