"""Generate Reports feature: produces a structured report with four sections:
Executive Summary, Detailed Analysis, Recommendations, and Sources.
"""

from __future__ import annotations

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.dto.responses import GenerateReportResponse
from research_agent.domain.entities import ReportContent, ResearchSession, Source
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

_REPORT_STRUCTURING_INSTRUCTIONS = """\
You are a report-structuring module. Given raw research context about a topic, \
produce a structured report as JSON ONLY (no markdown fences, no prose outside JSON) \
in exactly this shape:
{
  "title": "string",
  "executive_summary": "2-4 sentence high-level summary",
  "detailed_analysis": "several paragraphs of in-depth analysis",
  "recommendations": ["short actionable recommendation", "..."],
  "sources": [{"title": "string", "url": "string or null", "snippet": "string or null"}]
}
Base everything strictly on the provided context. If sources are present in the \
context (e.g. from web search results), extract them into the sources list.
"""


class ReportService:
    """Coordinates the agent + a structuring pass to build a ReportContent."""

    def __init__(self, orchestrator: AgentOrchestrator, client: OpenAIResponsesClient) -> None:
        self._orchestrator = orchestrator
        self._client = client

    async def generate_report(
        self, *, topic: str, context: str | None, session: ResearchSession
    ) -> GenerateReportResponse:
        if context:
            goal = f"Analyze the following context about '{topic}' and prepare it for a report:\n{context}"
        else:
            goal = f"Research '{topic}' thoroughly, gathering enough detail to write a full report."

        result = await self._orchestrator.run(goal=goal, session=session)

        structuring_prompt = (
            f"Topic: {topic}\n\nResearch findings:\n{result.final_answer}"
        )
        try:
            data = await self._client.structured_completion(
                prompt=structuring_prompt,
                instructions=_REPORT_STRUCTURING_INSTRUCTIONS,
            )
            report = ReportContent(
                title=data.get("title", topic),
                executive_summary=data.get("executive_summary", ""),
                detailed_analysis=data.get("detailed_analysis", result.final_answer),
                recommendations=data.get("recommendations", []),
                sources=[
                    Source(**s) for s in data.get("sources", []) if isinstance(s, dict) and s.get("title")
                ],
            )
        except Exception:  # noqa: BLE001 - degrade gracefully to an unstructured report
            logger.exception("Failed to structure report; falling back to raw content.")
            report = ReportContent(
                title=topic,
                executive_summary=result.final_answer[:400],
                detailed_analysis=result.final_answer,
                recommendations=[],
                sources=[],
            )

        return GenerateReportResponse(
            session_id=session.session_id,
            skills_used=[s.value for s in result.skills_used],
            report=report,
        )
