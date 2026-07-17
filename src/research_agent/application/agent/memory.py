"""Memory skill: manages a session's conversational and tool-call history."""

from __future__ import annotations

from research_agent.domain.entities import MemoryEntry, ResearchSession, ToolCallRecord
from research_agent.domain.value_objects import ToolName

_MAX_HISTORY_ENTRIES = 40


class AgentMemory:
    """Wraps a ResearchSession to provide bounded read/write memory access."""

    def __init__(self, session: ResearchSession) -> None:
        self._session = session

    @property
    def session(self) -> ResearchSession:
        return self._session

    def remember_turn(self, role: str, content: str) -> None:
        self._session.history.append(MemoryEntry(role=role, content=content))
        if len(self._session.history) > _MAX_HISTORY_ENTRIES:
            self._session.history = self._session.history[-_MAX_HISTORY_ENTRIES:]

    def remember_tool_call(
        self, tool: ToolName, arguments: dict, result: str, succeeded: bool = True
    ) -> None:
        self._session.tool_calls.append(
            ToolCallRecord(tool=tool, arguments=arguments, result=result, succeeded=succeeded)
        )

    def recent_history_as_text(self, max_entries: int = 10) -> str:
        recent = self._session.history[-max_entries:]
        return "\n".join(f"[{entry.role}] {entry.content}" for entry in recent)

    def recent_tool_results_as_text(self, max_entries: int = 10) -> str:
        recent = self._session.tool_calls[-max_entries:]
        return "\n".join(f"[{record.tool.value}] {record.result}" for record in recent)
