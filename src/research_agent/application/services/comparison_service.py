"""Compare Information feature: structured comparison of two items."""

from __future__ import annotations

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.dto.responses import CompareInformationResponse
from research_agent.domain.entities import ResearchSession


class ComparisonService:
    """Uses the agent to research and compare two items/topics."""

    def __init__(self, orchestrator: AgentOrchestrator) -> None:
        self._orchestrator = orchestrator

    async def compare(
        self,
        *,
        item_a: str,
        item_b: str,
        criteria: list[str],
        session: ResearchSession,
    ) -> CompareInformationResponse:
        criteria_text = f" Focus specifically on these criteria: {', '.join(criteria)}." if criteria else ""
        goal = (
            f"Research and compare '{item_a}' versus '{item_b}'.{criteria_text} "
            "Present the comparison as a clear breakdown of similarities, differences, "
            "and a brief recommendation of which is better suited for common use cases."
        )
        result = await self._orchestrator.run(goal=goal, session=session)
        return CompareInformationResponse(
            session_id=session.session_id,
            skills_used=[s.value for s in result.skills_used],
            comparison=result.final_answer,
        )
