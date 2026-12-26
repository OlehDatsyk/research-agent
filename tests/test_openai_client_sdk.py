"""OpenAIResponsesClient through the real OpenAI SDK, HTTP served by a mock transport.

The orchestrator tests replace the client with a fake, so these are the tests
that notice when the pinned SDK and the Responses API calls disagree.
"""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import AsyncMock

import httpx
from openai import AsyncOpenAI

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.tools.registry import ToolRegistry
from research_agent.config import Settings
from research_agent.domain.entities import ResearchSession
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.openai_client import OpenAIResponsesClient


def _response(output: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "id": "resp_1",
        "object": "response",
        "created_at": 0,
        "status": "completed",
        "model": "gpt-4.1-mini",
        "output": output,
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def _text(text: str) -> dict[str, Any]:
    return _response(
        [
            {
                "type": "message",
                "id": "msg_1",
                "status": "completed",
                "role": "assistant",
                "content": [{"type": "output_text", "text": text, "annotations": []}],
            }
        ]
    )


def _client(handler) -> OpenAIResponsesClient:
    client = OpenAIResponsesClient(Settings(OPENAI_API_KEY="sk-test"))
    client._client = AsyncOpenAI(  # swap in the mock transport
        api_key="sk-test",
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
        max_retries=0,
    )
    return client


async def test_simple_completion_calls_the_responses_endpoint():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=_text("  Paris.  "))

    client = _client(handler)
    answer = await client.simple_completion(prompt="Capital of France?", instructions="Be brief.")

    assert answer == "Paris."
    assert requests[0].url.path == "/v1/responses"
    body = json.loads(requests[0].content)
    assert body["instructions"] == "Be brief."
    assert body["input"] == [{"role": "user", "content": "Capital of France?"}]


async def test_agent_runs_a_tool_call_round_trip():
    """Plan, a calculator function call, its output sent back, then the answer."""
    bodies: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        bodies.append(body)
        if any(item.get("type") == "function_call_output" for item in body["input"]):
            return httpx.Response(200, json=_text("2 + 2 is 4."))
        if body.get("tools"):
            return httpx.Response(
                200,
                json=_response(
                    [
                        {
                            "type": "function_call",
                            "id": "fc_1",
                            "call_id": "call_1",
                            "name": ToolName.CALCULATOR.value,
                            "arguments": '{"expression": "2 + 2"}',
                            "status": "completed",
                        }
                    ]
                ),
            )
        plan = {"steps": [{"order": 1, "description": "Add", "tool": ToolName.CALCULATOR.value}]}
        return httpx.Response(200, json=_text(json.dumps(plan)))

    client = _client(handler)
    registry = ToolRegistry(client, document_store=AsyncMock(), enable_web_search=False)
    session = ResearchSession()
    result = await AgentOrchestrator(client, registry, max_iterations=3).run(
        goal="What is 2 + 2?", session=session
    )

    assert result.final_answer == "2 + 2 is 4."
    assert "2 + 2 = 4" in session.tool_calls[0].result
    tool_defs = next(b["tools"] for b in bodies if b.get("tools"))
    assert any(t["name"] == ToolName.CALCULATOR.value and t["type"] == "function" for t in tool_defs)
    sent_back = bodies[-1]["input"]
    assert {"type": "function_call_output", "call_id": "call_1"}.items() <= next(
        item for item in sent_back if item.get("type") == "function_call_output"
    ).items()
