"""Research Topics feature: runs the full agent loop on a research question."""

from __future__ import annotations

from research_agent.application.agent.orchestrator import AgentOrchestrator
from research_agent.application.dto.responses import ResearchTopicResponse
from research_agent.domain.entities import ResearchSession
from research_agent.logging_config import get_logger

logger = get_logger(__name__)


class ResearchService:
    """Coordinates the agent to research a topic end-to-end."""

    def __init__(self, orchestrator: AgentOrchestrator) -> None:
        self._orchestrator = orchestrator

    async def research_topic(self, *, topic: str, session: ResearchSession) -> ResearchTopicResponse:
        result = await self._orchestrator.run(goal=f"Research the following topic thoroughly and "
                                                     f"provide a well-organized answer: {topic}",
                                                session=session)
        return ResearchTopicResponse(
            session_id=session.session_id,
            skills_used=[s.value for s in result.skills_used],
            topic=topic,
            answer=result.final_answer,
            plan_steps=[step.description for step in result.plan.steps],
        )
