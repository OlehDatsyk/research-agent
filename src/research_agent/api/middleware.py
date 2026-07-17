"""Custom middleware: request logging and unified error handling."""

from __future__ import annotations

import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from research_agent.domain.exceptions import (
    ConfigurationError,
    InvalidDocumentError,
    ResearchAgentError,
    ToolExecutionError,
)
from research_agent.logging_config import get_logger

logger = get_logger(__name__)


async def request_logging_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Logs each request with a correlation id and timing."""
    request_id = uuid.uuid4().hex[:12]
    start = time.perf_counter()
    logger.info("[%s] --> %s %s", request_id, request.method, request.url.path)
    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.exception(
            "[%s] <-- %s %s failed after %.1fms", request_id, request.method, request.url.path, duration_ms
        )
        raise
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "[%s] <-- %s %s %d (%.1fms)",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


def register_exception_handlers(app) -> None:  # noqa: ANN001 - FastAPI app type
    """Registers translation of domain exceptions into clean JSON error responses."""

    @app.exception_handler(ConfigurationError)
    async def _configuration_error_handler(_: Request, exc: ConfigurationError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    @app.exception_handler(InvalidDocumentError)
    async def _invalid_document_handler(_: Request, exc: InvalidDocumentError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(ToolExecutionError)
    async def _tool_error_handler(_: Request, exc: ToolExecutionError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    @app.exception_handler(ResearchAgentError)
    async def _domain_error_handler(_: Request, exc: ResearchAgentError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
