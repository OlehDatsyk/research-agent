"""Domain-level exceptions.

These exceptions represent business-rule violations or domain errors and are
free of any framework or infrastructure concerns. Higher layers (API, services)
translate these into appropriate HTTP responses or user-facing messages.
"""

from __future__ import annotations


class ResearchAgentError(Exception):
    """Base class for all Research Agent domain errors."""


class ToolExecutionError(ResearchAgentError):
    """Raised when a tool fails to execute successfully."""

    def __init__(self, tool_name: str, message: str) -> None:
        self.tool_name = tool_name
        self.message = message
        super().__init__(f"Tool '{tool_name}' failed: {message}")


class ToolNotFoundError(ResearchAgentError):
    """Raised when the agent tries to call a tool that isn't registered."""

    def __init__(self, tool_name: str) -> None:
        self.tool_name = tool_name
        super().__init__(f"Tool '{tool_name}' is not registered.")


class AgentIterationLimitError(ResearchAgentError):
    """Raised when the agent exceeds its maximum reasoning/tool-calling loop."""

    def __init__(self, max_iterations: int) -> None:
        self.max_iterations = max_iterations
        super().__init__(
            f"Agent exceeded the maximum of {max_iterations} reasoning iterations "
            "without producing a final answer."
        )


class InvalidDocumentError(ResearchAgentError):
    """Raised when a supplied document (e.g. PDF) cannot be parsed."""


class ConfigurationError(ResearchAgentError):
    """Raised when required configuration (e.g. API keys) is missing or invalid."""
