from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.config import get_settings
from app.engines.director.director import direct_creatives
from app.engines.intent.service import understand_intent
from app.schemas.creative import (
    IntelligenceAnalyzeRequest,
    IntelligenceAnalyzeResponse,
)

router = APIRouter(prefix="/intelligence", tags=["intelligence"])


@router.post("/analyze", response_model=IntelligenceAnalyzeResponse)
def analyze_creative_prompt(payload: IntelligenceAnalyzeRequest) -> IntelligenceAnalyzeResponse:
    """Run Engine 01 (Intent Understanding + Text-Lock) and Engine 02 (Creative Director)."""
    settings = get_settings()
    brief, active_provider = understand_intent(payload)

    if brief.safety_blocked:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "safety_policy_blocked",
                "message": brief.safety_reason or "Request violates creative safety guidelines.",
            },
        )

    variations = direct_creatives(brief)
    return IntelligenceAnalyzeResponse(
        brief=brief,
        variations=variations,
        requested_provider=settings.llm_provider,
        active_provider=active_provider,
    )
