"""Report generation endpoint (Executive Summary, Detailed Analysis, Recommendations, Sources)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from research_agent.api.dependencies import get_memory_store_dep, get_report_service
from research_agent.application.dto.requests import GenerateReportRequest
from research_agent.application.dto.responses import GenerateReportResponse
from research_agent.application.services.report_service import ReportService
from research_agent.infrastructure.persistence.memory_store import SessionMemoryStore

router = APIRouter(prefix="/api/v1", tags=["reports"])


@router.post("/reports", response_model=GenerateReportResponse)
async def generate_report(
    request: GenerateReportRequest,
    service: Annotated[ReportService, Depends(get_report_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> GenerateReportResponse:
    """Generate Reports: produces a structured report with four sections -
    Executive Summary, Detailed Analysis, Recommendations, and Sources.
    """
    session = await memory_store.get_or_create(request.session_id)
    response = await service.generate_report(
        topic=request.topic, context=request.context, session=session
    )
    await memory_store.save(session)
    return response
