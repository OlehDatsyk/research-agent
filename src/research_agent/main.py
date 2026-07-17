"""Application entrypoint: builds and configures the FastAPI app.

Run with:
    uvicorn research_agent.main:app --reload
or simply:
    python -m research_agent.main
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from research_agent.api.middleware import register_exception_handlers, request_logging_middleware
from research_agent.api.routes import agent_routes, health_routes, report_routes
from research_agent.config import get_settings
from research_agent.logging_config import configure_logging, get_logger

_BASE_DIR = Path(__file__).resolve().parent
_STATIC_DIR = _BASE_DIR / "web" / "static"
_TEMPLATES_DIR = _BASE_DIR / "web" / "templates"

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting Research Agent (model=%s, web_search=%s)", settings.openai_model, settings.enable_web_search)
    if not settings.has_openai_key:
        logger.warning(
            "OPENAI_API_KEY is not set. Agent endpoints will return 503 until it is configured "
            "in your .env file."
        )
    yield
    logger.info("Shutting down Research Agent.")


def create_app() -> FastAPI:
    """Application factory - builds a fully configured FastAPI instance."""
    app = FastAPI(
        title="Research Agent",
        description=(
            "An autonomous AI research agent with planning, tool-calling, memory, and "
            "reasoning skills, built on FastAPI and the OpenAI Responses API."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.middleware("http")(request_logging_middleware)
    register_exception_handlers(app)

    from fastapi.middleware.cors import CORSMiddleware

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_routes.router)
    app.include_router(agent_routes.router)
    app.include_router(report_routes.router)

    if _STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

    templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(request, "index.html", {})

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "research_agent.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
    )
