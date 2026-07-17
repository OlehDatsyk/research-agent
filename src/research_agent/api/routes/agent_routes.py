"""Core agent feature endpoints: research, compare, summarize, extract, plan, references."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile, status

from research_agent.api.dependencies import (
    get_action_plan_service,
    get_comparison_service,
    get_extraction_service,
    get_memory_store_dep,
    get_reference_service,
    get_research_service,
    get_summarization_service,
)
from research_agent.application.dto.requests import (
    CompareInformationRequest,
    CreateActionPlanRequest,
    ExtractKeyFindingsRequest,
    GenerateReferencesRequest,
    ResearchTopicRequest,
    SummarizeArticleRequest,
)
from research_agent.application.dto.responses import (
    CompareInformationResponse,
    CreateActionPlanResponse,
    DocumentUploadResponse,
    ExtractKeyFindingsResponse,
    GenerateReferencesResponse,
    ResearchTopicResponse,
    SummarizeArticleResponse,
)
from research_agent.application.services.action_plan_service import ActionPlanService
from research_agent.application.services.comparison_service import ComparisonService
from research_agent.application.services.extraction_service import ExtractionService
from research_agent.application.services.reference_service import ReferenceService
from research_agent.application.services.research_service import ResearchService
from research_agent.application.services.summarization_service import SummarizationService
from research_agent.domain.exceptions import InvalidDocumentError
from research_agent.infrastructure.pdf_parser import extract_text_from_pdf
from research_agent.infrastructure.persistence.document_store import (
    DocumentStore,
    get_document_store,
)
from research_agent.infrastructure.persistence.memory_store import SessionMemoryStore

router = APIRouter(prefix="/api/v1", tags=["agent"])

_MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB


@router.post("/research", response_model=ResearchTopicResponse)
async def research_topic(
    request: ResearchTopicRequest,
    service: Annotated[ResearchService, Depends(get_research_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> ResearchTopicResponse:
    """Research Topics: runs the full agent (plan -> tools -> reasoning) on a topic."""
    session = await memory_store.get_or_create(request.session_id)
    response = await service.research_topic(topic=request.topic, session=session)
    await memory_store.save(session)
    return response


@router.post("/compare", response_model=CompareInformationResponse)
async def compare_information(
    request: CompareInformationRequest,
    service: Annotated[ComparisonService, Depends(get_comparison_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> CompareInformationResponse:
    """Compare Information: researches and contrasts two items."""
    session = await memory_store.get_or_create(request.session_id)
    response = await service.compare(
        item_a=request.item_a, item_b=request.item_b, criteria=request.criteria, session=session
    )
    await memory_store.save(session)
    return response


@router.post("/summarize", response_model=SummarizeArticleResponse)
async def summarize_article(
    request: SummarizeArticleRequest,
    service: Annotated[SummarizationService, Depends(get_summarization_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> SummarizeArticleResponse:
    """Summarize Articles: condenses raw text or an uploaded PDF's content."""
    session = await memory_store.get_or_create(request.session_id)
    response = await service.summarize(
        text=request.text,
        document_id=request.document_id,
        max_sentences=request.max_sentences,
        session=session,
    )
    await memory_store.save(session)
    return response


@router.post("/extract-findings", response_model=ExtractKeyFindingsResponse)
async def extract_key_findings(
    request: ExtractKeyFindingsRequest,
    service: Annotated[ExtractionService, Depends(get_extraction_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> ExtractKeyFindingsResponse:
    """Extract Key Findings: pulls atomic factual findings out of text/a document."""
    session = await memory_store.get_or_create(request.session_id)
    response = await service.extract(
        text=request.text,
        document_id=request.document_id,
        max_findings=request.max_findings,
        session=session,
    )
    await memory_store.save(session)
    return response


@router.post("/action-plan", response_model=CreateActionPlanResponse)
async def create_action_plan(
    request: CreateActionPlanRequest,
    service: Annotated[ActionPlanService, Depends(get_action_plan_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> CreateActionPlanResponse:
    """Create Action Plans: turns an objective (with optional context) into concrete steps."""
    session = await memory_store.get_or_create(request.session_id)
    response = await service.create_action_plan(
        objective=request.objective, context=request.context, session=session
    )
    await memory_store.save(session)
    return response


@router.post("/references", response_model=GenerateReferencesResponse)
async def generate_references(
    request: GenerateReferencesRequest,
    service: Annotated[ReferenceService, Depends(get_reference_service)],
    memory_store: Annotated[SessionMemoryStore, Depends(get_memory_store_dep)],
) -> GenerateReferencesResponse:
    """Generate References: researches a topic and returns a structured source list."""
    session = await memory_store.get_or_create(request.session_id)
    response = await service.generate_references(topic=request.topic, session=session)
    await memory_store.save(session)
    return response


@router.post(
    "/documents",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile,
    document_store: Annotated[DocumentStore, Depends(get_document_store)],
) -> DocumentUploadResponse:
    """Uploads a PDF, extracts its text, and returns a document_id for later use
    with the pdf_reader tool, summarizer, or key-findings extraction.
    """
    if file.content_type not in ("application/pdf", "application/x-pdf"):
        raise InvalidDocumentError("Only PDF files are supported.")

    contents = await file.read(_MAX_UPLOAD_BYTES + 1)
    if len(contents) > _MAX_UPLOAD_BYTES:
        raise InvalidDocumentError("PDF exceeds the 15 MB upload limit.")

    text = extract_text_from_pdf(contents)
    document_id = await document_store.add(text)

    return DocumentUploadResponse(
        document_id=document_id,
        filename=file.filename or "document.pdf",
        characters_extracted=len(text),
    )
