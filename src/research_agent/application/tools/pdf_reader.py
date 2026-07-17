"""PDF reader tool: retrieves previously-uploaded PDF text by document id.

PDFs are uploaded via the `/api/v1/documents` endpoint, which extracts their
text up front (see `infrastructure/pdf_parser.py`) and stores it in the
in-memory document store. The agent tool then simply looks the text up by
id - this keeps the tool-calling loop fast and avoids re-parsing binary
data inside a function call.
"""

from __future__ import annotations

from typing import Any

from research_agent.application.tools.base import BaseTool
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.persistence.document_store import DocumentStore

_MAX_RETURN_CHARS = 12_000


class PdfReaderTool(BaseTool):
    """Reads the extracted text content of a previously uploaded PDF document."""

    name = ToolName.PDF_READER
    description = (
        "Retrieve the extracted text content of a PDF document that was previously "
        "uploaded by the user, given its document_id. Use this when the user references "
        "an uploaded PDF or asks you to analyze/summarize a document."
    )

    def __init__(self, document_store: DocumentStore) -> None:
        self._document_store = document_store

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "document_id": {
                    "type": "string",
                    "description": "The id of the previously uploaded PDF document.",
                }
            },
            "required": ["document_id"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> str:
        document_id = kwargs.get("document_id", "")
        if not document_id or not isinstance(document_id, str):
            raise ToolExecutionError(self.name.value, "Missing 'document_id' argument.")

        text = await self._document_store.get(document_id)
        if text is None:
            raise ToolExecutionError(
                self.name.value,
                f"No uploaded document found with id '{document_id}'. "
                "Upload it first via the documents endpoint.",
            )
        return text[:_MAX_RETURN_CHARS]
