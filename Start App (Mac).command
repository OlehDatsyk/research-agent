#!/usr/bin/env bash
# Research Agent - macOS Launcher
# Double-click this file in Finder to install (if needed) and start the app.

set -u
cd "$(dirname "$0")"

echo "============================================================="
echo "  Research Agent - macOS Launcher (Was made by Oleh Datsyk)"
echo "============================================================="
echo

fail() {
    echo
    echo "ERROR: $1"
    echo "See INSTRUCTION.md for detailed setup help."
    echo
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
}

# --- 1. Verify Python is installed ---
echo "[1/6] Checking for Python..."
PYTHON_BIN=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN="python"
else
    fail "Python was not found. Install Python 3.12+ from https://www.python.org/downloads/ (see INSTRUCTION.md section 1)."
fi
"$PYTHON_BIN" --version
echo "Python found."
echo

# --- 2/3. Create and activate virtual environment ---
echo "[2/6] Checking for virtual environment..."
if [ ! -f ".venv/bin/activate" ]; then
    echo "Virtual environment not found. Creating one now..."
    "$PYTHON_BIN" -m venv .venv || fail "Failed to create the virtual environment."
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi
echo

echo "[3/6] Activating virtual environment..."
# shellcheck disable=SC1091
source ".venv/bin/activate" || fail "Failed to activate the virtual environment."
echo "Activated."
echo

# --- 4. Install dependencies if missing ---
echo "[4/6] Checking dependencies..."
if ! python -c "import fastapi, uvicorn, openai, pydantic" >/dev/null 2>&1; then
    echo "Some dependencies are missing. Installing from requirements.txt..."
    pip install -r requirements.txt || fail "Dependency installation failed. Check your internet connection."
    echo "Dependencies installed."
else
    echo "All required dependencies are already installed."
fi
echo

# --- 5. Verify .env file ---
echo "[5/6] Checking configuration..."
if [ ! -f ".env" ]; then
    echo "No .env file found. Creating one from .env.example..."
    cp ".env.example" ".env"
    echo
    echo "================================================================"
    echo "  A new .env file was created."
    echo "  Please open it and set your OPENAI_API_KEY before continuing."
    echo "  See INSTRUCTION.md sections 9-11 for step-by-step help."
    echo "================================================================"
    echo
    read -n 1 -s -r -p "Press any key to continue..."
    echo
fi

if grep -q "OPENAI_API_KEY=sk-your-key-here" ".env" 2>/dev/null; then
    echo
    echo "================================================================"
    echo "  WARNING: Your OPENAI_API_KEY still looks like the placeholder"
    echo "  value. The app will start, but AI features will not work until"
    echo "  you set a real key in the .env file."
    echo "  See INSTRUCTION.md sections 10-11 for how to get one."
    echo "================================================================"
    echo
fi
echo

# --- 6. Launch the application ---
echo "[6/6] Starting Research Agent..."
echo
echo "The app will be available at http://127.0.0.1:8000"
echo "Press CTRL+C in this window to stop the server."
echo

uvicorn research_agent.main:app --host 127.0.0.1 --port 8000 --app-dir src

status=$?
if [ $status -ne 0 ]; then
    echo
    echo "================================================================"
    echo "  The application exited with an error (code $status)."
    echo "  See INSTRUCTION.md sections 19-20 for common fixes."
    echo "================================================================"
    echo
    read -n 1 -s -r -p "Press any key to close this window..."
fi
