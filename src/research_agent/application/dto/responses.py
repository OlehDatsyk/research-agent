"""Outbound response DTOs for the API layer."""

from __future__ import annotations

from pydantic import BaseModel

from research_agent.domain.entities import ActionItem, KeyFinding, ReportContent, Source


class AgentMetaResponse(BaseModel):
    """Common metadata included with agent-produced results."""

    session_id: str
    skills_used: list[str] = []


class ResearchTopicResponse(AgentMetaResponse):
    topic: str
    answer: str
    plan_steps: list[str] = []


class CompareInformationResponse(AgentMetaResponse):
    comparison: str


class GenerateReportResponse(AgentMetaResponse):
    report: ReportContent


class SummarizeArticleResponse(AgentMetaResponse):
    summary: str


class ExtractKeyFindingsResponse(AgentMetaResponse):
    findings: list[KeyFinding]


class CreateActionPlanResponse(AgentMetaResponse):
    objective: str
    action_items: list[ActionItem]


class GenerateReferencesResponse(AgentMetaResponse):
    topic: str
    sources: list[Source]


class AgentRunResponse(AgentMetaResponse):
    goal: str
    answer: str
    plan_steps: list[str] = []


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    characters_extracted: int


class ErrorResponse(BaseModel):
    detail: str
