"""In-process store for extracted PDF text, keyed by generated document id."""

from __future__ import annotations

import asyncio
from collections import OrderedDict
from uuid import uuid4

_MAX_DOCUMENTS = 200


class DocumentStore:
    """A bounded, in-memory store mapping document_id -> extracted text."""

    def __init__(self, max_documents: int = _MAX_DOCUMENTS) -> None:
        self._documents: OrderedDict[str, str] = OrderedDict()
        self._lock = asyncio.Lock()
        self._max_documents = max_documents

    async def add(self, text: str) -> str:
        document_id = uuid4().hex
        async with self._lock:
            self._documents[document_id] = text
            self._documents.move_to_end(document_id)
            if len(self._documents) > self._max_documents:
                self._documents.popitem(last=False)
        return document_id

    async def get(self, document_id: str) -> str | None:
        async with self._lock:
            return self._documents.get(document_id)


_store_singleton: DocumentStore | None = None


def get_document_store() -> DocumentStore:
    global _store_singleton
    if _store_singleton is None:
        _store_singleton = DocumentStore()
    return _store_singleton
