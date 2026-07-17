"""Tests for the AgentOrchestrator's plan -> tool-call -> reason loop, using a
fully mocked OpenAIResponsesClient so no real network calls are made.
"""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.tools.registry import ToolRegistry
from research_agent.domain.entities import ResearchSession
from research_agent.domain.value_objects import ToolName


class _FakeClient:
    """A stand-in for OpenAIResponsesClient with fully scripted behavior."""

    model = "gpt-4.1-mini"

    def __init__(self):
        self.create_response = AsyncMock()
        self.simple_completion = AsyncMock(return_value="Final synthesized answer.")
        self.structured_completion = AsyncMock(
            return_value={"steps": [{"order": 1, "description": "Search the web", "tool": "web_search"}]}
        )

    @staticmethod
    def extract_output_text(response) -> str:
        return response.get("output_text", "")

    @staticmethod
    def extract_tool_calls(response) -> list[dict]:
        return response.get("tool_calls", [])


@pytest.mark.asyncio
async def test_orchestrator_returns_direct_answer_when_no_tools_requested():
    client = _FakeClient()
    client.create_response.return_value = {"output_text": "Direct answer, no tools needed.", "tool_calls": []}

    registry = ToolRegistry(client, document_store=AsyncMock(), enable_web_search=False)
    orchestrator = AgentOrchestrator(client, registry, max_iterations=3)

    session = ResearchSession()
    result = await orchestrator.run(goal="What is 2+2 conceptually?", session=session)

    assert result.final_answer == "Direct answer, no tools needed."
    assert result.plan.goal == "What is 2+2 conceptually?"


@pytest.mark.asyncio
async def test_orchestrator_executes_calculator_tool_then_synthesizes():
    client = _FakeClient()
    tool_call_response = {
        "output_text": "",
        "tool_calls": [
            {"call_id": "call_1", "name": ToolName.CALCULATOR.value, "arguments": '{"expression": "2 + 2"}'}
        ],
    }
    final_response = {"output_text": "", "tool_calls": []}
    client.create_response.side_effect = [tool_call_response, final_response]

    registry = ToolRegistry(client, document_store=AsyncMock(), enable_web_search=False)
    orchestrator = AgentOrchestrator(client, registry, max_iterations=3)

    session = ResearchSession()
    result = await orchestrator.run(goal="What is 2 + 2?", session=session)

    assert result.final_answer == "Final synthesized answer."
    assert any(record.tool == ToolName.CALCULATOR for record in session.tool_calls)
    assert "2 + 2 = 4" in session.tool_calls[0].result


@pytest.mark.asyncio
async def test_orchestrator_handles_unknown_tool_gracefully():
    client = _FakeClient()
    tool_call_response = {
        "output_text": "",
        "tool_calls": [{"call_id": "call_1", "name": "not_a_real_tool", "arguments": "{}"}],
    }
    final_response = {"output_text": "", "tool_calls": []}
    client.create_response.side_effect = [tool_call_response, final_response]

    registry = ToolRegistry(client, document_store=AsyncMock(), enable_web_search=False)
    orchestrator = AgentOrchestrator(client, registry, max_iterations=3)

    session = ResearchSession()
    result = await orchestrator.run(goal="Do something odd", session=session)

    assert result.final_answer == "Final synthesized answer."
