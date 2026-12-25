"""Tests for PDF text extraction, including encrypted documents."""

from __future__ import annotations

import io

import pytest
from pypdf import PdfWriter

from research_agent.domain.exceptions import InvalidDocumentError
from research_agent.infrastructure.pdf_parser import extract_text_from_pdf


def _blank_pdf(user_password: str | None = None) -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    if user_password is not None:
        # RC4 needs no optional crypto dependency.
        writer.encrypt(user_password=user_password, owner_password="owner", algorithm="RC4-128")
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_rejects_non_pdf_bytes():
    with pytest.raises(InvalidDocumentError, match="Could not read PDF"):
        extract_text_from_pdf(b"definitely not a pdf" * 5)


def test_blank_pdf_has_no_extractable_text():
    with pytest.raises(InvalidDocumentError, match="No extractable text"):
        extract_text_from_pdf(_blank_pdf())


def test_pdf_encrypted_with_empty_password_is_opened():
    # Decryption succeeds, so the failure is the (blank) content, not the encryption.
    with pytest.raises(InvalidDocumentError, match="No extractable text"):
        extract_text_from_pdf(_blank_pdf(user_password=""))


def test_password_protected_pdf_is_rejected_cleanly():
    with pytest.raises(InvalidDocumentError, match="encrypted"):
        extract_text_from_pdf(_blank_pdf(user_password="secret"))


@pytest.mark.asyncio
async def test_uploading_password_protected_pdf_returns_422(async_client):
    response = await async_client.post(
        "/api/v1/documents",
        files={"file": ("locked.pdf", _blank_pdf(user_password="secret"), "application/pdf")},
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "PDF is encrypted and could not be decrypted."}
