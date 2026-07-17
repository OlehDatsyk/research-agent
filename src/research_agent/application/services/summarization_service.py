"""Summarize Articles feature."""

from __future__ import annotations

from research_agent.application.dto.responses import SummarizeArticleResponse
from research_agent.application.tools.summarizer import SummarizerTool
from research_agent.domain.entities import ResearchSession
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.infrastructure.persistence.document_store import DocumentStore


class SummarizationService:
    """Summarizes raw article text or a previously uploaded PDF document."""

    def __init__(self, summarizer: SummarizerTool, document_store: DocumentStore) -> None:
        self._summarizer = summarizer
        self._document_store = document_store

    async def summarize(
        self,
        *,
        text: str | None,
        document_id: str | None,
        max_sentences: int,
        session: ResearchSession,
    ) -> SummarizeArticleResponse:
        content = text
        if not content and document_id:
            content = await self._document_store.get(document_id)
        if not content:
            raise ToolExecutionError(
                "summarizer", "Provide either 'text' or a valid 'document_id' to summarize."
            )

        summary = await self._summarizer.execute(text=content, max_sentences=max_sentences)
        return SummarizeArticleResponse(
            session_id=session.session_id,
            skills_used=["reasoning"],
            summary=summary,
        )
