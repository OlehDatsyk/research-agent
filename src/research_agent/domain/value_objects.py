"""Domain value objects: small immutable types with no identity of their own."""

from __future__ import annotations

from enum import StrEnum


class ToolName(StrEnum):
    """The set of tools the agent is allowed to invoke."""

    WEB_SEARCH = "web_search"
    CALCULATOR = "calculator"
    SUMMARIZER = "summarizer"
    TRANSLATOR = "translator"
    PDF_READER = "pdf_reader"


class AgentSkill(StrEnum):
    """The cognitive skills the agent exercises during a research task."""

    PLANNING = "planning"
    TOOL_CALLING = "tool_calling"
    MEMORY = "memory"
    REASONING = "reasoning"


class ReportSection(StrEnum):
    """The canonical sections of a generated report."""

    EXECUTIVE_SUMMARY = "executive_summary"
    DETAILED_ANALYSIS = "detailed_analysis"
    RECOMMENDATIONS = "recommendations"
    SOURCES = "sources"
