"""Inbound request DTOs for the API layer."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchTopicRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=2000, description="Topic to research.")
    session_id: str | None = Field(default=None, description="Existing session id, if any.")


class CompareInformationRequest(BaseModel):
    item_a: str = Field(..., min_length=1, max_length=2000)
    item_b: str = Field(..., min_length=1, max_length=2000)
    criteria: list[str] = Field(
        default_factory=list, description="Optional specific criteria to compare on."
    )
    session_id: str | None = None


class GenerateReportRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=2000)
    context: str | None = Field(
        default=None, description="Optional pre-gathered context/notes to base the report on."
    )
    session_id: str | None = None


class SummarizeArticleRequest(BaseModel):
    text: str | None = Field(default=None, description="Raw article text to summarize.")
    document_id: str | None = Field(
        default=None, description="Id of a previously uploaded PDF document to summarize."
    )
    max_sentences: int = Field(default=5, ge=1, le=20)
    session_id: str | None = None


class ExtractKeyFindingsRequest(BaseModel):
    text: str | None = None
    document_id: str | None = None
    max_findings: int = Field(default=7, ge=1, le=25)
    session_id: str | None = None


class CreateActionPlanRequest(BaseModel):
    objective: str = Field(..., min_length=3, max_length=2000)
    context: str | None = None
    session_id: str | None = None


class GenerateReferencesRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=2000)
    session_id: str | None = None


class AgentRunRequest(BaseModel):
    """Free-form request that routes through the full agent loop."""

    goal: str = Field(..., min_length=3, max_length=4000)
    session_id: str | None = None
