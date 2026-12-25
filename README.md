# Research Agent

> **Live demo:** [research-agent-yqto.onrender.com](https://research-agent-yqto.onrender.com) · **Repository:** [OlehDatsyk/research-agent](https://github.com/OlehDatsyk/research-agent)
>
> Hosted on Render's free plan, so the first visit after a quiet spell can take up to a minute while the service wakes up.

An autonomous AI research agent built with **FastAPI**, **Pydantic v2**, and the **OpenAI Responses API**, structured with **Clean Architecture**.

> New to Python, VS Code, or APIs? Skip straight to **[INSTRUCTION.md](INSTRUCTION.md)** for a complete zero-to-running walkthrough.

## Features

| Category | Capabilities |
|---|---|
| **Agent features** | Research Topics . Compare Information . Generate Reports . Summarize Articles . Extract Key Findings . Create Action Plans . Generate References |
| **Agent skills** | Planning . Tool Calling . Memory . Reasoning |
| **Tools** | Web Search . Calculator . Summarizer . Translator . PDF Reader |
| **Report sections** | Executive Summary . Detailed Analysis . Recommendations . Sources |

## Architecture

Clean Architecture with four layers, each depending only inward:

```
domain <- entities, value objects, exceptions (no framework deps)
application <- agent (planner/memory/reasoning/orchestrator), tools, services, DTOs
infrastructure <- OpenAI client, PDF parsing, in-memory stores
api <- FastAPI routes, dependency wiring, middleware
```

```
src/research_agent/
├── domain/ # entities.py, value_objects.py, exceptions.py
├── application/
│   ├── agent/ # planner.py, memory.py, reasoning.py, orchestrator.py
│   ├── tools/ # web_search.py, calculator.py, summarizer.py, translator.py, pdf_reader.py
│   ├── services/ # one service per feature (research, compare, report, ...)
│   └── dto/ # requests.py, responses.py
├── infrastructure/
│   ├── openai_client.py # the only module that calls the OpenAI SDK
│   ├── pdf_parser.py
│   └── persistence/ # in-memory session/document stores
├── api/
│   ├── routes/ # agent_routes.py, report_routes.py, health_routes.py
│   ├── dependencies.py
│   └── middleware.py
├── web/ # minimal built-in UI (templates + static)
├── config.py # pydantic-settings configuration
├── logging_config.py
└── main.py # FastAPI app factory / entrypoint
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env # then edit .env and add your OPENAI_API_KEY
uvicorn research_agent.main:app --reload --app-dir src
```

Open http://127.0.0.1:8000 for the built-in web UI, or http://127.0.0.1:8000/docs for interactive API docs.

Windows and macOS users can also just double-click **`Start App.bat`** or **`Start App (Mac).command`** - see [INSTRUCTION.md](INSTRUCTION.md).

## API overview

All endpoints are under `/api/v1`. Every request/response includes a `session_id` so conversational memory persists across calls.

| Endpoint | Feature |
|---|---|
| `POST /api/v1/research` | Research Topics |
| `POST /api/v1/compare` | Compare Information |
| `POST /api/v1/reports` | Generate Reports |
| `POST /api/v1/summarize` | Summarize Articles |
| `POST /api/v1/extract-findings` | Extract Key Findings |
| `POST /api/v1/action-plan` | Create Action Plans |
| `POST /api/v1/references` | Generate References |
| `POST /api/v1/documents` | Upload a PDF for use with `pdf_reader` |
| `GET /health`, `GET /health/ready` | Health checks |

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests fully mock the OpenAI client - no API key or network access is required to run them.
GitHub Actions runs them on every push to `main` and every pull request.

## Configuration

All configuration is via environment variables (see `.env.example`):

| Variable | Description | Default |
|---|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key | *(required)* |
| `OPENAI_MODEL` | Model used for reasoning & tool calling | `gpt-4.1-mini` |
| `ENABLE_WEB_SEARCH` | Enable the hosted web search tool | `true` |
| `AGENT_MAX_ITERATIONS` | Max tool-calling loop iterations | `6` |
| `APP_HOST` / `APP_PORT` | Server bind address | `127.0.0.1` / `8000` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `*` |

## License

MIT
