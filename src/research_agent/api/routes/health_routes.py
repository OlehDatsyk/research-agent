"""Health and readiness endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from research_agent.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Liveness probe - always returns ok if the process is running."""
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness_check(settings: Annotated[Settings, Depends(get_settings)]) -> dict[str, object]:
    """Readiness probe - reports whether required configuration is present."""
    return {
        "status": "ready" if settings.has_openai_key else "not_ready",
        "openai_configured": settings.has_openai_key,
        "model": settings.openai_model,
        "web_search_enabled": settings.enable_web_search,
    }
