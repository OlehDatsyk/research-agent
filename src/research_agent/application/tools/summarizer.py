"""Summarizer tool: condenses text into a shorter summary via the LLM."""

from __future__ import annotations

from typing import Any

from research_agent.application.tools.base import BaseTool
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.openai_client import OpenAIResponsesClient

_MAX_INPUT_CHARS = 20_000


class SummarizerTool(BaseTool):
    """Summarizes a block of text into key points."""

    name = ToolName.SUMMARIZER
    description = (
        "Summarize a block of text into a concise summary. Use this to condense long "
        "articles, search results, or documents before reasoning about them."
    )

    def __init__(self, client: OpenAIResponsesClient) -> None:
        self._client = client

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to summarize."},
                "max_sentences": {
                    "type": "integer",
                    "description": "Target maximum number of sentences in the summary.",
                    "default": 5,
                },
            },
            "required": ["text"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> str:
        text = kwargs.get("text", "")
        max_sentences = kwargs.get("max_sentences", 5)
        if not text or not isinstance(text, str):
            raise ToolExecutionError(self.name.value, "Missing 'text' argument.")

        truncated = text[:_MAX_INPUT_CHARS]
        try:
            summary = await self._client.simple_completion(
                prompt=truncated,
                instructions=(
                    f"Summarize the following text in at most {max_sentences} sentences. "
                    "Be faithful to the source, factual, and concise. Do not add opinions."
                ),
                temperature=0.2,
            )
        except Exception as exc:  # noqa: BLE001
            raise ToolExecutionError(self.name.value, str(exc)) from exc
        return summary
