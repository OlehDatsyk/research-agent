"""In-process session memory store.

For a lightweight, dependency-free deployment we keep session memory in an
in-memory dictionary guarded by an asyncio lock. This is intentionally
simple: swapping in Redis or a database later only requires implementing
the same interface (`SessionMemoryStore`) against a persistent backend.
"""

from __future__ import annotations

import asyncio
from collections import OrderedDict

from research_agent.domain.entities import ResearchSession

_MAX_SESSIONS = 500


class SessionMemoryStore:
    """A bounded, in-memory store of ResearchSession objects keyed by id."""

    def __init__(self, max_sessions: int = _MAX_SESSIONS) -> None:
        self._sessions: OrderedDict[str, ResearchSession] = OrderedDict()
        self._max_sessions = max_sessions
        self._lock = asyncio.Lock()

    async def get_or_create(self, session_id: str | None) -> ResearchSession:
        async with self._lock:
            if session_id and session_id in self._sessions:
                self._sessions.move_to_end(session_id)
                return self._sessions[session_id]

            session = ResearchSession(session_id=session_id) if session_id else ResearchSession()
            self._sessions[session.session_id] = session
            self._sessions.move_to_end(session.session_id)

            if len(self._sessions) > self._max_sessions:
                self._sessions.popitem(last=False)

            return session

    async def save(self, session: ResearchSession) -> None:
        async with self._lock:
            self._sessions[session.session_id] = session
            self._sessions.move_to_end(session.session_id)

    async def get(self, session_id: str) -> ResearchSession | None:
        async with self._lock:
            return self._sessions.get(session_id)

    async def clear(self, session_id: str) -> None:
        async with self._lock:
            self._sessions.pop(session_id, None)


# Process-wide singleton so all requests share the same in-memory sessions.
_store_singleton: SessionMemoryStore | None = None


def get_memory_store() -> SessionMemoryStore:
    global _store_singleton
    if _store_singleton is None:
        _store_singleton = SessionMemoryStore()
    return _store_singleton
