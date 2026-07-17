"""Tool registry: wires up all available tools and exposes them to the agent."""

from __future__ import annotations

from research_agent.application.tools.base import BaseTool
from research_agent.application.tools.calculator import CalculatorTool
from research_agent.application.tools.pdf_reader import PdfReaderTool
from research_agent.application.tools.summarizer import SummarizerTool
from research_agent.application.tools.translator import TranslatorTool
from research_agent.application.tools.web_search import WebSearchTool
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.infrastructure.persistence.document_store import DocumentStore


class ToolRegistry:
    """Holds the concrete tool instances available to the agent for one request."""

    def __init__(
        self,
        client: OpenAIResponsesClient,
        document_store: DocumentStore,
        *,
        enable_web_search: bool = True,
    ) -> None:
        tools: list[BaseTool] = [
            CalculatorTool(),
            SummarizerTool(client),
            TranslatorTool(client),
            PdfReaderTool(document_store),
        ]
        if enable_web_search:
            tools.append(WebSearchTool(client))

        self._tools: dict[ToolName, BaseTool] = {tool.name: tool for tool in tools}

    def get(self, name: str) -> BaseTool | None:
        try:
            tool_name = ToolName(name)
        except ValueError:
            return None
        return self._tools.get(tool_name)

    def all(self) -> list[BaseTool]:
        return list(self._tools.values())

    def definitions(self) -> list[dict]:
        return [tool.definition for tool in self._tools.values()]
