"""Domain entities: core Pydantic models shared across the application.

These models describe the shape of the agent's world - plans, memory,
sources, and reports - independent of how they arrive over HTTP or how
they're produced by the LLM.
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, Field

from research_agent.domain.value_objects import AgentSkill, ReportSection, ToolName


class Source(BaseModel):
    """A single reference/citation discovered during research."""

    title: str
    url: str | None = None
    snippet: str | None = None
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class KeyFinding(BaseModel):
    """A single extracted, atomic fact or insight."""

    statement: str
    supporting_source: str | None = None
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)


class ActionItem(BaseModel):
    """A single actionable step in a generated action plan."""

    step_number: int
    title: str
    description: str
    owner_suggestion: str | None = None
    priority: str = Field(default="medium", description="low | medium | high")


class PlanStep(BaseModel):
    """One step in the agent's plan for accomplishing a task."""

    order: int
    description: str
    tool: ToolName | None = None
    completed: bool = False
    result_summary: str | None = None


class AgentPlan(BaseModel):
    """The agent's plan: an ordered sequence of steps toward a goal."""

    goal: str
    steps: list[PlanStep] = Field(default_factory=list)
    skills_used: list[AgentSkill] = Field(default_factory=list)


class ToolCallRecord(BaseModel):
    """An audit record of a single tool invocation made by the agent."""

    tool: ToolName
    arguments: dict
    result: str
    succeeded: bool = True


class MemoryEntry(BaseModel):
    """A single turn stored in the agent's session memory."""

    role: str  # "user" | "assistant" | "tool"
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ReportContent(BaseModel):
    """The structured content of a generated report."""

    title: str
    executive_summary: str
    detailed_analysis: str
    recommendations: list[str] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)

    def section(self, section: ReportSection) -> str:
        """Return the raw text for a given report section."""
        mapping = {
            ReportSection.EXECUTIVE_SUMMARY: self.executive_summary,
            ReportSection.DETAILED_ANALYSIS: self.detailed_analysis,
            ReportSection.RECOMMENDATIONS: "\n".join(self.recommendations),
            ReportSection.SOURCES: "\n".join(s.title for s in self.sources),
        }
        return mapping[section]


class ResearchSession(BaseModel):
    """A single research session tracked in memory, keyed by session_id."""

    session_id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    history: list[MemoryEntry] = Field(default_factory=list)
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    plan: AgentPlan | None = None
