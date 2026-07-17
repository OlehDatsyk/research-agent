# INSTRUCTION.md - Research Agent, Zero to Running

This guide assumes you have **never** used Python, Visual Studio Code, Git, FastAPI, or the OpenAI API before. Follow every step in order - nothing is skipped. Copy-paste the commands exactly as written.

---

## Table of contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git (optional)](#3-installing-git-optional)
4. [Installing required VS Code extensions](#4-installing-required-vs-code-extensions)
5. [Opening the project](#5-opening-the-project)
6. [Creating a virtual environment](#6-creating-a-virtual-environment)
7. [Activating the virtual environment](#7-activating-the-virtual-environment)
8. [Installing dependencies](#8-installing-dependencies)
9. [Creating the .env file](#9-creating-the-env-file)
10. [Obtaining API keys](#10-obtaining-api-keys)
11. [Configuring environment variables](#11-configuring-environment-variables)
12. [Running the application](#12-running-the-application)
13. [Opening the web interface](#13-opening-the-web-interface)
14. [Testing every feature](#14-testing-every-feature)
15. [Running automated tests](#15-running-automated-tests)
16. [Updating dependencies](#16-updating-dependencies)
17. [Project architecture](#17-project-architecture)
18. [Folder structure](#18-folder-structure)
19. [Common errors](#19-common-errors)
20. [Troubleshooting](#20-troubleshooting)
21. [FAQ](#21-faq)
22. [Security best practices](#22-security-best-practices)
23. [Next learning steps](#23-next-learning-steps)

---

## 1. Installing Python

The project requires **Python 3.12 or newer**.

### Windows

1. Go to https://www.python.org/downloads/
2. Click the yellow **"Download Python 3.x.x"** button.
3. Run the downloaded installer.
4. **Very important:** on the first installer screen, check the box **"Add python.exe to PATH"** at the bottom before clicking Install.
5. Click **Install Now** and wait for it to finish.
6. Open the **Start Menu**, type `cmd`, and press Enter to open Command Prompt.
7. Type the following and press Enter:

   ```bash
   python --version
   ```

   Expected output:

   ```
   Python 3.12.3
   ```

   (Any 3.12+ version is fine.)

### macOS

1. Go to https://www.python.org/downloads/
2. Download the macOS installer and run it (follow the on-screen prompts).
3. Open **Terminal** (press `Cmd + Space`, type `Terminal`, press Enter).
4. Type:

   ```bash
   python3 --version
   ```

   Expected output:

   ```
   Python 3.12.3
   ```

| Problem | Fix |
|---|---|
| `python` not recognized | Reinstall and make sure "Add to PATH" was checked (Windows), or use `python3` instead of `python` (macOS/Linux) |
| Version below 3.12 | Install a newer version from python.org; multiple versions can coexist |

---

## 2. Installing Visual Studio Code

1. Go to https://code.visualstudio.com/
2. Click **Download** for your operating system.
3. Run the installer and accept the default options.
4. Launch Visual Studio Code once installation finishes.

---

## 3. Installing Git (optional)

Git is only needed if you want to clone the repository from GitHub or track your own changes with version control. If you already have the project folder on your computer (e.g. downloaded as a ZIP), you can skip this section.

### Windows

1. Go to https://git-scm.com/download/win and download the installer.
2. Run it, keeping all default options, and click **Next** through the screens.

### macOS

1. Open **Terminal**.
2. Type:

   ```bash
   git --version
   ```

3. If Git isn't installed, macOS will prompt you to install the "Command Line Developer Tools" - click **Install** and wait.

### Verify

```bash
git --version
```

Expected output (version number may vary):

```
git version 2.43.0
```

---

## 4. Installing required VS Code extensions

1. Open Visual Studio Code.
2. Click the **Extensions** icon in the left sidebar (it looks like four squares, one detached).
3. Search for and install each of these:

| Extension | Publisher | Purpose |
|---|---|---|
| Python | Microsoft | Python language support, debugging, linting |
| Pylance | Microsoft | Fast, accurate autocomplete and type checking |
| Jinja | wholroyd (or similar) | Syntax highlighting for the HTML template |

4. After installing, restart VS Code (close and reopen it) so the extensions activate fully.

---

## 5. Opening the project

1. If you downloaded the project as a ZIP file, right-click it and choose **Extract All** (Windows) or double-click it (macOS) to unzip it somewhere easy to find, like your Desktop.
2. Open Visual Studio Code.
3. Go to **File -> Open Folder...** (macOS: **File -> Open...**).
4. Select the `research-agent` folder (the one containing `README.md`, `requirements.txt`, and `src/`).
5. Click **Select Folder** / **Open**.

You should see the file explorer on the left showing folders like `src`, `tests`, and files like `README.md`.

---

## 6. Creating a virtual environment

A virtual environment is an isolated, private copy of Python just for this project, so its dependencies don't clash with anything else on your computer.

1. In VS Code, open a terminal: **Terminal -> New Terminal** (or press `` Ctrl+` ``).
2. Make sure the terminal's current folder is the project root (`research-agent`). You should see something like `PS C:\Users\you\Desktop\research-agent>` or `you@mac research-agent %`.
3. Run:

   **Windows:**
   ```bash
   python -m venv .venv
   ```

   **macOS:**
   ```bash
   python3 -m venv .venv
   ```

4. This creates a new folder named `.venv` inside the project. This folder is intentionally excluded from Git (see `.gitignore`) and does not need to be uploaded anywhere.

---

## 7. Activating the virtual environment

Activating "switches on" the virtual environment so that any Python commands you run use its isolated copy of Python and packages.

**Windows (Command Prompt):**
```bash
.venv\Scripts\activate
```

**Windows (PowerShell):**
```bash
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

Once active, your terminal prompt will show `(.venv)` at the start of the line, e.g.:

```
(.venv) PS C:\Users\you\Desktop\research-agent>
```

> If PowerShell shows an error about "running scripts is disabled", run this once, then try activating again:
> ```bash
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

---

## 8. Installing dependencies

With the virtual environment **active** (you see `(.venv)` in the prompt), run:

```bash
pip install -r requirements.txt
```

This downloads and installs FastAPI, the OpenAI SDK, and everything else the project needs. It usually takes 30-90 seconds.

Expected output ends with something like:

```
Successfully installed fastapi-0.115.6 openai-1.59.6 pydantic-2.10.4 ...
```

If you also want to run the automated test suite later, install the development dependencies too:

```bash
pip install -r requirements-dev.txt
```

---

## 9. Creating the .env file

The `.env` file holds secret configuration (like your API key) that should never be shared or committed to GitHub.

1. In the VS Code file explorer, find `.env.example` in the project root.
2. Make a copy of it named exactly `.env`:

   **Windows:**
   ```bash
   copy .env.example .env
   ```

   **macOS:**
   ```bash
   cp .env.example .env
   ```

3. You should now see a new `.env` file in the file explorer (it may be greyed out - that's normal, it means Git is ignoring it, which is intentional).

---

## 10. Obtaining API keys

The project needs an **OpenAI API key** to power the agent.

1. Go to https://platform.openai.com/ and sign up or log in.
2. Go to https://platform.openai.com/api-keys.
3. Click **Create new secret key**.
4. Give it a name (e.g. `research-agent-local`) and click **Create**.
5. **Copy the key immediately** - it starts with `sk-` and will not be shown again after you close the dialog.
6. Make sure your OpenAI account has billing set up at https://platform.openai.com/account/billing - API usage is paid, separate from any ChatGPT subscription.

---

## 11. Configuring environment variables

1. Open the `.env` file in VS Code (click it in the file explorer).
2. Find the line:

   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

3. Replace `sk-your-key-here` with the key you copied in step 10, so it looks like:

   ```
   OPENAI_API_KEY=sk-abc123...yourrealkey
   ```

4. Save the file (`Ctrl+S` / `Cmd+S`).

The other variables in `.env` have sensible defaults and don't need to change for local use. Full reference:

| Variable | Meaning | Default |
|---|---|---|
| `OPENAI_API_KEY` | Your secret API key | *(you must set this)* |
| `OPENAI_MODEL` | Which OpenAI model the agent uses | `gpt-4.1-mini` |
| `ENABLE_WEB_SEARCH` | Turns the web search tool on/off | `true` |
| `AGENT_MAX_ITERATIONS` | Max tool-calling loops per request | `6` |
| `APP_HOST` | Server address | `127.0.0.1` |
| `APP_PORT` | Server port | `8000` |
| `LOG_LEVEL` | How much detail is logged | `INFO` |
| `CORS_ORIGINS` | Allowed cross-origin domains | `*` |

---

## 12. Running the application

With the virtual environment active and `.env` configured, start the server:

```bash
uvicorn research_agent.main:app --reload --app-dir src
```

Expected output:

```
INFO:     Will watch for changes in these directories: [...]
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
2026-07-17 10:00:00 | INFO     | research_agent.main | Starting Research Agent (model=gpt-4.1-mini, web_search=True)
INFO:     Application startup complete.
```

Leave this terminal window open - closing it stops the server. To stop it manually, click into the terminal and press `Ctrl+C`.

> Prefer not to type commands at all? See the **Startup Scripts** section in `README.md` - just double-click `Start App.bat` (Windows) or `Start App (Mac).command` (macOS).

---

## 13. Opening the web interface

1. With the server running, open your web browser.
2. Go to: **http://127.0.0.1:8000**
3. You should see the **Research Agent** page with tabs for each feature (Research Topics, Compare Information, Generate Reports, etc.).
4. Interactive API documentation (for developers) is available at **http://127.0.0.1:8000/docs**.

---

## 14. Testing every feature

Try each tab in the web UI with a simple example:

| Tab | Example input | What to expect |
|---|---|---|
| **Research Topics** | "Benefits of solar energy" | A well-organized written answer |
| **Compare Information** | Item A: "Python", Item B: "JavaScript" | A structured comparison |
| **Generate Reports** | "Remote work trends in 2026" | Executive Summary, Detailed Analysis, Recommendations, Sources |
| **Summarize Articles** | Paste any paragraph of text | A shorter summary |
| **Extract Key Findings** | Paste any paragraph of text | A bulleted list of atomic facts |
| **Create Action Plans** | "Launch a personal blog in 30 days" | Numbered, prioritized steps |
| **Generate References** | "History of the internet" | A list of sources with links |
| **Upload PDF** | Any PDF file | A `document_id` you can paste into Summarize/Extract Findings |

Each request may take anywhere from a few seconds to under a minute, since the agent may call tools (like web search) multiple times before responding - watch the terminal running the server for live log messages showing its progress.

---

## 15. Running automated tests

The project ships with a test suite that runs without needing a real API key (all OpenAI calls are mocked).

1. Make sure development dependencies are installed:
   ```bash
   pip install -r requirements-dev.txt
   ```
2. Run:
   ```bash
   pytest
   ```
3. Expected output:
   ```
   ................                                                    [100%]
   13 passed in 0.76s
   ```

---

## 16. Updating dependencies

To check for and install newer versions of dependencies later:

```bash
pip install --upgrade -r requirements.txt
```

To see what's currently installed and its version:

```bash
pip list
```

To regenerate a locked list of exact installed versions (useful before sharing your environment):

```bash
pip freeze > requirements-lock.txt
```

---

## 17. Project architecture

Research Agent follows **Clean Architecture**: code is organized into layers, and each layer only depends on the layers "inside" it - never the other way around.

```
 ┌──────────────────────────────────────────────────┐
 │  api/            (FastAPI routes, HTTP)          │
 │    ┌──────────────────────────────────────────┐  │
 │    │  application/  (services, agent, tools)  │  │
 │    │    ┌─────────────────────────────────┐   │  │
 │    │    │  domain/   (entities, rules)    │   │  │
 │    │    └─────────────────────────────────┘   │  │
 │    └──────────────────────────────────────────┘  │
 │  infrastructure/ (OpenAI SDK, PDF parsing,       │
 │                    in-memory storage)            │
 └──────────────────────────────────────────────────┘
```

- **domain/** - pure business objects (a `Source`, a `KeyFinding`, an `AgentPlan`) with no framework code at all.
- **application/** - the agent's brain: `planner.py` (Planning), `orchestrator.py` (Tool Calling loop), `memory.py` (Memory), `reasoning.py` (Reasoning), plus one *service* per feature (Research, Compare, Report, ...), and the five *tools* (web search, calculator, summarizer, translator, PDF reader).
- **infrastructure/** - the only place that talks to the OpenAI SDK (`openai_client.py`), reads PDFs (`pdf_parser.py`), and stores session/document data in memory.
- **api/** - FastAPI routers that translate HTTP requests into calls on application services, plus logging middleware and error handling.

This separation means you could swap FastAPI for another web framework, or the OpenAI SDK for a different provider, by only touching the outer layers.

---

## 18. Folder structure

```
research-agent/
├── INSTRUCTION.md <- this file
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .gitignore
├── Start App.bat <- Windows one-click launcher
├── Start App (Mac).command <- macOS one-click launcher
├── src/research_agent/
│   ├── main.py <- FastAPI app entrypoint
│   ├── config.py <- environment variable settings
│   ├── logging_config.py
│   ├── domain/ <- entities, value objects, exceptions
│   ├── application/
│   │   ├── agent/ <- planner, memory, reasoning, orchestrator
│   │   ├── tools/ <- web_search, calculator, summarizer, translator, pdf_reader
│   │   ├── services/ <- one service per feature
│   │   └── dto/ <- request/response models
│   ├── infrastructure/ <- OpenAI client, PDF parsing, storage
│   ├── api/ <- routes, dependencies, middleware
│   └── web/ <- built-in UI (HTML/CSS/JS)
└── tests/ <- automated tests
```

---

## 19. Common errors

| Error message | Cause | Fix |
|---|---|---|
| `'python' is not recognized as an internal or external command` | Python not on PATH | Reinstall Python and check "Add to PATH" (section 1) |
| `No module named uvicorn` / `No module named fastapi` | Dependencies not installed, or venv not activated | Activate `.venv` (section 7), then `pip install -r requirements.txt` |
| `OPENAI_API_KEY is not configured` (in browser or terminal) | `.env` missing or key not set | Follow sections 9-11 |
| `AuthenticationError: Incorrect API key provided` | Wrong or expired key | Generate a new key at platform.openai.com/api-keys |
| `Address already in use` | Port 8000 already used by another program | Stop the other program, or change `APP_PORT` in `.env` |
| Browser shows "This site can't be reached" | Server isn't running, or wrong URL | Check the terminal is still running uvicorn; confirm URL is `http://127.0.0.1:8000` |
| PDF upload fails with "Only PDF files are supported" | Wrong file type selected | Choose a `.pdf` file |
| `RateLimitError` | Too many requests, or no billing configured | Check usage/billing at platform.openai.com |

---

## 20. Troubleshooting

**The terminal prompt doesn't show `(.venv)`**
The virtual environment isn't active. Re-run the activation command from section 7 in the *same* terminal you'll run commands in.

**`pip install` seems stuck or very slow**
Large first-time downloads (like `uvicorn[standard]`) can take a minute on slow connections - wait it out. If it truly hangs for 5+ minutes, cancel with `Ctrl+C` and re-run.

**The web page loads but every button shows an error**
The server likely can't reach OpenAI. Check the terminal log for the actual error, and re-verify your `.env` file's `OPENAI_API_KEY`.

**I edited a file but nothing changed when I refresh the browser**
Make sure you started uvicorn with `--reload` (see section 12) so it picks up file changes automatically, and make sure you saved the file.

**"Permission denied" running `Start App (Mac).command`**
Run this once in Terminal from the project folder:
```bash
chmod +x "Start App (Mac).command"
```
Then double-click it again.

---

## 21. FAQ

**Do I need to pay for anything?**
Visual Studio Code, Python, and this project are all free. OpenAI API usage is paid per request based on tokens used - costs for casual testing are typically a few cents.

**Can I use a different AI model?**
Yes - change `OPENAI_MODEL` in `.env` to any model your account has access to that supports the Responses API.

**Does this store my data anywhere permanently?**
No. Sessions, uploaded PDFs, and conversation memory are all kept in server memory only and are lost when the server restarts. There is no database.

**Can multiple people use this at once?**
Yes for local testing, though it's designed as a single-process development server. For production use with many users, you would deploy behind a proper ASGI server setup (e.g. multiple Uvicorn/Gunicorn workers) and swap the in-memory stores for a real database/cache.

**Why does a request sometimes take a while?**
The agent may call tools (like web search) multiple times in a loop before it has enough information to answer - this is the "Tool Calling" and "Reasoning" skills at work.

---

## 22. Security best practices

- **Never commit your `.env` file.** It's already listed in `.gitignore`, but always double-check before pushing to GitHub.
- **Never share your API key** in chat, screenshots, or code - treat it like a password.
- **Rotate your key** immediately at platform.openai.com/api-keys if you ever accidentally expose it.
- **Set spending limits** in your OpenAI account dashboard to avoid unexpected charges.
- **Don't set `CORS_ORIGINS=*`** if you deploy this publicly - restrict it to your actual frontend domain.
- **Validate file uploads**: the app already restricts uploads to PDFs under 15 MB, but if you extend it, keep validating file type and size server-side.

---

## 23. Next learning steps

- **FastAPI docs**: https://fastapi.tiangolo.com/ - learn more about routes, dependency injection, and validation.
- **Pydantic v2 docs**: https://docs.pydantic.dev/latest/ - learn more about data validation and settings management.
- **OpenAI Responses API docs**: https://platform.openai.com/docs/api-reference/responses
- **Python official tutorial**: https://docs.python.org/3/tutorial/
- **Git basics**: https://git-scm.com/book/en/v2/Getting-Started-Git-Basics
- Try extending the agent with a new tool (copy an existing file in `src/research_agent/application/tools/`, implement `execute()`, and register it in `registry.py`).
- Try adding a new feature endpoint by copying the pattern in `application/services/` and `api/routes/agent_routes.py`.
