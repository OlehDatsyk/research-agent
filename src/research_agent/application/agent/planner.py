"""Planning skill: breaks a research goal down into an ordered plan."""

from __future__ import annotations

from research_agent.domain.entities import AgentPlan, PlanStep
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

_PLANNER_INSTRUCTIONS = """\
You are the planning module of a research agent. Given a user goal, break it \
down into a short ordered list of concrete steps needed to accomplish it \
thoroughly. For each step, decide whether it requires one of these tools: \
web_search, calculator, summarizer, translator, pdf_reader - or none.

Respond with ONLY valid JSON in this exact shape, no prose, no markdown fences:
{
  "steps": [
    {"order": 1, "description": "...", "tool": "web_search" or null}
  ]
}
Keep the plan to at most 5 steps.
"""


class Planner:
    """Produces an AgentPlan for a given research goal using the LLM."""

    def __init__(self, client: OpenAIResponsesClient) -> None:
        self._client = client

    async def create_plan(self, goal: str) -> AgentPlan:
        try:
            data = await self._client.structured_completion(
                prompt=f"User goal: {goal}",
                instructions=_PLANNER_INSTRUCTIONS,
            )
            raw_steps = data.get("steps", [])
            steps = [
                PlanStep(
                    order=item.get("order", index + 1),
                    description=item.get("description", ""),
                    tool=_safe_tool(item.get("tool")),
                )
                for index, item in enumerate(raw_steps)
                if item.get("description")
            ]
        except Exception:  # noqa: BLE001 - fall back to a minimal default plan
            logger.exception("Planning failed; falling back to a default single-step plan.")
            steps = [PlanStep(order=1, description=f"Research: {goal}", tool=ToolName.WEB_SEARCH)]

        if not steps:
            steps = [PlanStep(order=1, description=f"Research: {goal}", tool=ToolName.WEB_SEARCH)]

        return AgentPlan(goal=goal, steps=steps)


def _safe_tool(value: str | None) -> ToolName | None:
    if not value:
        return None
    try:
        return ToolName(value)
    except ValueError:
        return None
