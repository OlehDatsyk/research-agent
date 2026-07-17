"""Extract Key Findings feature."""

from __future__ import annotations

from research_agent.application.dto.responses import ExtractKeyFindingsResponse
from research_agent.domain.entities import KeyFinding, ResearchSession
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.infrastructure.persistence.document_store import DocumentStore
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

_EXTRACTION_INSTRUCTIONS = """\
You extract key findings from text. Respond with ONLY valid JSON in this shape, \
no prose, no markdown fences:
{
  "findings": [
    {"statement": "atomic factual finding", "supporting_source": "string or null", "confidence": 0.0-1.0}
  ]
}
Extract at most {max_findings} of the most important, atomic, factual findings.
"""


class ExtractionService:
    """Extracts a structured list of key findings from text or an uploaded document."""

    def __init__(self, client: OpenAIResponsesClient, document_store: DocumentStore) -> None:
        self._client = client
        self._document_store = document_store

    async def extract(
        self,
        *,
        text: str | None,
        document_id: str | None,
        max_findings: int,
        session: ResearchSession,
    ) -> ExtractKeyFindingsResponse:
        content = text
        if not content and document_id:
            content = await self._document_store.get(document_id)
        if not content:
            raise ToolExecutionError(
                "extraction", "Provide either 'text' or a valid 'document_id' to extract findings from."
            )

        instructions = _EXTRACTION_INSTRUCTIONS.replace("{max_findings}", str(max_findings))
        try:
            data = await self._client.structured_completion(
                prompt=content[:20_000], instructions=instructions
            )
            findings = [
                KeyFinding(**item)
                for item in data.get("findings", [])
                if isinstance(item, dict) and item.get("statement")
            ][:max_findings]
        except Exception:  # noqa: BLE001
            logger.exception("Key finding extraction failed.")
            findings = []

        return ExtractKeyFindingsResponse(
            session_id=session.session_id,
            skills_used=["reasoning"],
            findings=findings,
        )
