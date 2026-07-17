"""Tests for health/readiness endpoints."""

from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_health_check(async_client):
    response = await async_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_readiness_check(async_client):
    response = await async_client.get("/health/ready")
    assert response.status_code == 200
    body = response.json()
    assert "status" in body
    assert "openai_configured" in body


@pytest.mark.asyncio
async def test_index_page_serves_html(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert "Research Agent" in response.text
