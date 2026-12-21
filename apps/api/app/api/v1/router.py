from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.assets import router as assets_router
from app.api.v1.creatives import router as creatives_router
from app.api.v1.health import router as health_router
from app.api.v1.intelligence import router as intelligence_router
from app.api.v1.styles import router as styles_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)
api_router.include_router(intelligence_router)
api_router.include_router(styles_router)
api_router.include_router(assets_router)
api_router.include_router(creatives_router)
