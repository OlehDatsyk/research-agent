"""Tests for ReportService's structuring of research output into a ReportContent."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from research_agent.application.services.report_service import ReportService
from research_agent.domain.entities import ResearchSession
from research_agent.domain.value_objects import AgentSkill


class _FakeOrchestratorResult:
    def __init__(self, final_answer: str, skills_used: list[AgentSkill]):
        self.final_answer = final_answer
        self.skills_used = skills_used


@pytest.mark.asyncio
async def test_generate_report_builds_structured_sections():
    orchestrator = AsyncMock()
    orchestrator.run.return_value = _FakeOrchestratorResult(
        final_answer="Solar panel efficiency has improved significantly since 2020.",
        skills_used=[AgentSkill.PLANNING, AgentSkill.REASONING],
    )

    client = AsyncMock()
    client.structured_completion.return_value = {
        "title": "Solar Panel Efficiency Trends",
        "executive_summary": "Efficiency gains have accelerated.",
        "detailed_analysis": "Detailed multi-paragraph analysis here.",
        "recommendations": ["Invest in R&D", "Monitor material costs"],
        "sources": [{"title": "Example Source", "url": "https://example.com", "snippet": "..."}],
    }

    service = ReportService(orchestrator, client)
    session = ResearchSession()

    response = await service.generate_report(topic="Solar panels", context=None, session=session)

    assert response.report.title == "Solar Panel Efficiency Trends"
    assert response.report.recommendations == ["Invest in R&D", "Monitor material costs"]
    assert response.report.sources[0].title == "Example Source"
    assert "planning" in response.skills_used


@pytest.mark.asyncio
async def test_generate_report_falls_back_on_structuring_failure():
    orchestrator = AsyncMock()
    orchestrator.run.return_value = _FakeOrchestratorResult(
        final_answer="Raw unstructured research findings.",
        skills_used=[AgentSkill.REASONING],
    )

    client = AsyncMock()
    client.structured_completion.side_effect = RuntimeError("model returned garbage")

    service = ReportService(orchestrator, client)
    session = ResearchSession()

    response = await service.generate_report(topic="Fallback topic", context=None, session=session)

    assert response.report.title == "Fallback topic"
    assert response.report.detailed_analysis == "Raw unstructured research findings."
