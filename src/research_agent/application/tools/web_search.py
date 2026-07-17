"""Web search tool.

Delegates to OpenAI's hosted web search tool via the Responses API so the
project needs no separate search-engine API key or extra HTTP dependency.
"""

from __future__ import annotations

from typing import Any

from research_agent.application.tools.base import BaseTool
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.logging_config import get_logger

logger = get_logger(__name__)


class WebSearchTool(BaseTool):
    """Searches the web for up-to-date information using OpenAI's hosted tool."""

    name = ToolName.WEB_SEARCH
    description = (
        "Search the public web for current information, facts, news, or sources on a "
        "topic. Returns a synthesized answer with citations. Use this whenever you need "
        "information that might be recent or that you are not certain about."
    )

    def __init__(self, client: OpenAIResponsesClient) -> None:
        self._client = client

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query, e.g. 'latest breakthroughs in solid-state batteries 2026'",
                }
            },
            "required": ["query"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> str:
        query = kwargs.get("query", "")
        if not query or not isinstance(query, str):
            raise ToolExecutionError(self.name.value, "Missing 'query' argument.")

        try:
            response = await self._client.create_response(
                input_messages=[{"role": "user", "content": query}],
                instructions=(
                    "You are a web research assistant. Search the web for the query and "
                    "return a concise, factual answer followed by a short list of the "
                    "source titles and URLs you used, formatted as:\n"
                    "ANSWER: <answer>\nSOURCES:\n- <title> | <url>"
                ),
                tools=[{"type": "web_search_preview"}],
                tool_choice="auto",
            )
        except Exception as exc:  # noqa: BLE001 - surfaced as a tool execution error
            logger.exception("Web search failed for query: %s", query)
            raise ToolExecutionError(self.name.value, str(exc)) from exc

        text = self._client.extract_output_text(response)
        if not text:
            raise ToolExecutionError(self.name.value, "Web search returned no content.")
        return text
