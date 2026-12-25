"""PDF text extraction using pypdf."""

from __future__ import annotations

import io

from pypdf import PasswordType, PdfReader
from pypdf.errors import PdfReadError

from research_agent.domain.exceptions import InvalidDocumentError
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

MAX_PAGES = 200


def extract_text_from_pdf(file_bytes: bytes, *, max_pages: int = MAX_PAGES) -> str:
    """Extract plain text from a PDF's bytes.

    Raises InvalidDocumentError if the file cannot be parsed as a PDF.
    """
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except PdfReadError as exc:
        raise InvalidDocumentError(f"Could not read PDF file: {exc}") from exc

    if reader.is_encrypted:
        try:
            result = reader.decrypt("")
        except Exception as exc:  # noqa: BLE001 - pypdf raises varied errors
            raise InvalidDocumentError("PDF is encrypted and could not be decrypted.") from exc
        # A wrong password is reported by the return value, not an exception.
        if result == PasswordType.NOT_DECRYPTED:
            raise InvalidDocumentError("PDF is encrypted and could not be decrypted.")

    pages_text: list[str] = []
    for index, page in enumerate(reader.pages):
        if index >= max_pages:
            logger.warning("PDF exceeds %d pages; truncating extraction.", max_pages)
            break
        try:
            pages_text.append(page.extract_text() or "")
        except Exception as exc:  # noqa: BLE001 - defensive, per-page extraction can fail
            logger.warning("Failed to extract text from page %d: %s", index, exc)

    text = "\n".join(pages_text).strip()
    if not text:
        raise InvalidDocumentError("No extractable text was found in the PDF.")
    return text
