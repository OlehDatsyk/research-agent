"""Base interface that every agent tool must implement.

Each tool exposes:
- a JSON-schema `definition` describing its callable signature (fed to the
  OpenAI Responses API as a function tool), and
- an async `execute(**kwargs)` method that performs the tool's work.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from research_agent.domain.value_objects import ToolName


class BaseTool(ABC):
    """Abstract base class for all tools available to the agent."""

    name: ToolName
    description: str

    @property
    @abstractmethod
    def parameters_schema(self) -> dict[str, Any]:
        """JSON schema for this tool's parameters (Responses API function format)."""

    @abstractmethod
    async def execute(self, **kwargs: Any) -> str:
        """Run the tool and return a plain-text result the model can read."""

    @property
    def definition(self) -> dict[str, Any]:
        """Full function-tool definition for the OpenAI Responses API."""
        return {
            "type": "function",
            "name": self.name.value,
            "description": self.description,
            "parameters": self.parameters_schema,
        }
