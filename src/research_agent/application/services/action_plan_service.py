"""Create Action Plans feature."""

from __future__ import annotations

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.dto.responses import CreateActionPlanResponse
from research_agent.domain.entities import ActionItem, ResearchSession
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

_ACTION_PLAN_INSTRUCTIONS = """\
You convert research/context into a concrete action plan. Respond with ONLY \
valid JSON, no prose, no markdown fences, in this shape:
{
  "action_items": [
    {
      "step_number": 1,
      "title": "short title",
      "description": "what to do and why",
      "owner_suggestion": "string or null",
      "priority": "low" | "medium" | "high"
    }
  ]
}
Produce 3 to 8 concrete, sequential, actionable steps.
"""


class ActionPlanService:
    """Uses the agent (optionally) plus a structuring pass to build an action plan."""

    def __init__(self, orchestrator: AgentOrchestrator, client: OpenAIResponsesClient) -> None:
        self._orchestrator = orchestrator
        self._client = client

    async def create_action_plan(
        self, *, objective: str, context: str | None, session: ResearchSession
    ) -> CreateActionPlanResponse:
        if context:
            base_context = context
            skills_used = ["reasoning"]
        else:
            goal = f"Research what's needed to accomplish this objective: {objective}"
            result = await self._orchestrator.run(goal=goal, session=session)
            base_context = result.final_answer
            skills_used = [s.value for s in result.skills_used]

        prompt = f"Objective: {objective}\n\nContext:\n{base_context}"
        try:
            data = await self._client.structured_completion(
                prompt=prompt, instructions=_ACTION_PLAN_INSTRUCTIONS
            )
            items = [
                ActionItem(**item)
                for item in data.get("action_items", [])
                if isinstance(item, dict) and item.get("title")
            ]
        except Exception:  # noqa: BLE001
            logger.exception("Action plan structuring failed.")
            items = []

        return CreateActionPlanResponse(
            session_id=session.session_id,
            skills_used=skills_used,
            objective=objective,
            action_items=items,
        )
