"""Generate References feature: produces a source/citation list for a topic."""

from __future__ import annotations

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.dto.responses import GenerateReferencesResponse
from research_agent.domain.entities import ResearchSession, Source
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

_REFERENCE_INSTRUCTIONS = """\
Extract a clean reference list from the given research context. Respond with \
ONLY valid JSON, no prose, no markdown fences, in this shape:
{"sources": [{"title": "string", "url": "string or null", "snippet": "short string or null"}]}
Include only sources that are actually present in the context. Do not invent URLs.
"""


class ReferenceService:
    """Researches a topic via the agent, then extracts a structured reference list."""

    def __init__(self, orchestrator: AgentOrchestrator, client: OpenAIResponsesClient) -> None:
        self._orchestrator = orchestrator
        self._client = client

    async def generate_references(
        self, *, topic: str, session: ResearchSession
    ) -> GenerateReferencesResponse:
        goal = f"Research '{topic}' and gather credible sources with URLs where possible."
        result = await self._orchestrator.run(goal=goal, session=session)

        context = f"{result.final_answer}\n\n{session.tool_calls[-1].result if session.tool_calls else ''}"
        try:
            data = await self._client.structured_completion(
                prompt=context, instructions=_REFERENCE_INSTRUCTIONS
            )
            sources = [
                Source(**item)
                for item in data.get("sources", [])
                if isinstance(item, dict) and item.get("title")
            ]
        except Exception:  # noqa: BLE001
            logger.exception("Reference extraction failed.")
            sources = []

        return GenerateReferencesResponse(
            session_id=session.session_id,
            skills_used=[s.value for s in result.skills_used],
            topic=topic,
            sources=sources,
        )
