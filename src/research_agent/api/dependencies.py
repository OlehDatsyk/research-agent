"""FastAPI dependency providers.

Wires infrastructure and application-layer objects together per-request.
The OpenAI client and stores are cheap to construct / are singletons, so
this keeps request handling code simple while remaining easy to test (every
dependency can be overridden via FastAPI's `app.dependency_overrides`).
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, status

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.services.action_plan_service import ActionPlanService
from research_agent.application.services.comparison_service import ComparisonService
from research_agent.application.services.extraction_service import ExtractionService
from research_agent.application.services.reference_service import ReferenceService
from research_agent.application.services.report_service import ReportService
from research_agent.application.services.research_service import ResearchService
from research_agent.application.services.summarization_service import SummarizationService
from research_agent.application.tools.registry import ToolRegistry
from research_agent.application.tools.summarizer import SummarizerTool
from research_agent.config import Settings, get_settings
from research_agent.domain.entities import ResearchSession
from research_agent.domain.exceptions import ConfigurationError
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.infrastructure.persistence.document_store import (
    DocumentStore,
    get_document_store,
)
from research_agent.infrastructure.persistence.memory_store import (
    SessionMemoryStore,
    get_memory_store,
)


def get_app_settings() -> Settings:
    return get_settings()


@lru_cache
def _cached_openai_client() -> OpenAIResponsesClient:
    return OpenAIResponsesClient(get_settings())


def get_openai_client() -> OpenAIResponsesClient:
    try:
        return _cached_openai_client()
    except ConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc


def get_document_store_dep() -> DocumentStore:
    return get_document_store()


def get_memory_store_dep() -> SessionMemoryStore:
    return get_memory_store()


def get_tool_registry(
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
    document_store: Annotated[DocumentStore, Depends(get_document_store_dep)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> ToolRegistry:
    return ToolRegistry(client, document_store, enable_web_search=settings.enable_web_search)


def get_orchestrator(
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
    tools: Annotated[ToolRegistry, Depends(get_tool_registry)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> AgentOrchestrator:
    return AgentOrchestrator(client, tools, max_iterations=settings.agent_max_iterations)


async def get_session(
    session_id: str | None,
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> ResearchSession:
    return await memory_store.get_or_create(session_id)


def get_research_service(
    orchestrator: Annotated[AgentOrchestrator, Depends(get_orchestrator)],
) -> ResearchService:
    return ResearchService(orchestrator)


def get_comparison_service(
    orchestrator: Annotated[AgentOrchestrator, Depends(get_orchestrator)],
) -> ComparisonService:
    return ComparisonService(orchestrator)


def get_report_service(
    orchestrator: Annotated[AgentOrchestrator, Depends(get_orchestrator)],
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
) -> ReportService:
    return ReportService(orchestrator, client)


def get_summarization_service(
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
    document_store: Annotated[DocumentStore, Depends(get_document_store_dep)],
) -> SummarizationService:
    return SummarizationService(SummarizerTool(client), document_store)


def get_extraction_service(
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
    document_store: Annotated[DocumentStore, Depends(get_document_store_dep)],
) -> ExtractionService:
    return ExtractionService(client, document_store)


def get_action_plan_service(
    orchestrator: Annotated[AgentOrchestrator, Depends(get_orchestrator)],
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
) -> ActionPlanService:
    return ActionPlanService(orchestrator, client)


def get_reference_service(
    orchestrator: Annotated[AgentOrchestrator, Depends(get_orchestrator)],
    client: Annotated[OpenAIResponsesClient, Depends(get_openai_client)],
) -> ReferenceService:
    return ReferenceService(orchestrator, client)
