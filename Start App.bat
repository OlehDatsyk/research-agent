@echo off
setlocal EnableDelayedExpansion
title Research Agent - Launcher
cd /d "%~dp0"

echo ===============================================================
echo   Research Agent - Windows Launcher (Was made by Oleh Datsyk)
echo ===============================================================
echo.

REM --- 1. Check Python is installed ---
echo [1/6] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Python was not found on your system.
    echo Please install Python 3.12+ from https://www.python.org/downloads/
    echo IMPORTANT: check "Add python.exe to PATH" during installation.
    echo See INSTRUCTION.md section 1 for a full walkthrough.
    echo.
    pause
    exit /b 1
)
python --version
echo Python found.
echo.

REM --- 2. Check / create virtual environment ---
echo [2/6] Checking for virtual environment...
if not exist ".venv\Scripts\activate.bat" (
    echo Virtual environment not found. Creating one now...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)
echo.

REM --- 3. Activate virtual environment ---
echo [3/6] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo ERROR: Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo Activated.
echo.

REM --- 4. Install dependencies if missing ---
echo [4/6] Checking dependencies...
python -c "import fastapi, uvicorn, openai, pydantic" >nul 2>nul
if errorlevel 1 (
    echo Some dependencies are missing. Installing from requirements.txt...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Dependency installation failed. Check your internet connection.
        pause
        exit /b 1
    )
    echo Dependencies installed.
) else (
    echo All required dependencies are already installed.
)
echo.

REM --- 5. Verify .env file ---
echo [5/6] Checking configuration...
if not exist ".env" (
    echo .env file not found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo ================================================================
    echo   A new .env file was created.
    echo   Please open it and set your OPENAI_API_KEY before continuing.
    echo   See INSTRUCTION.md sections 9-11 for step-by-step help.
    echo ================================================================
    echo.
    pause
)

findstr /C:"OPENAI_API_KEY=sk-your-key-here" ".env" >nul 2>nul
if not errorlevel 1 (
    echo.
    echo ================================================================
    echo   WARNING: Your OPENAI_API_KEY still looks like the placeholder
    echo   value. The app will start, but AI features will not work until
    echo   you set a real key in the .env file.
    echo   See INSTRUCTION.md sections 10-11 for how to get one.
    echo ================================================================
    echo.
)
echo.

REM --- 6. Launch the application ---
echo [6/6] Starting Research Agent...
echo.
echo The app will be available at http://127.0.0.1:8000
echo Press CTRL+C in this window to stop the server.
echo.

uvicorn research_agent.main:app --host 127.0.0.1 --port 8000 --app-dir src

if errorlevel 1 (
    echo.
    echo ================================================================
    echo   The application exited with an error. See the messages above.
    echo   Common causes are listed in INSTRUCTION.md section 19-20.
    echo ================================================================
    echo.
    pause
)

endlocal
