@echo off
REM Contract Playbook Enforcement Engine — One-command launcher (Windows)
REM Usage: start.bat

echo.
echo ==========================================
echo   Contract Playbook Enforcement Engine
echo ==========================================
echo.

REM Check Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python is not installed.
    echo Install Python 3.11+ from https://python.org or use Docker:
    echo   docker compose up
    pause
    exit /b 1
)

REM Create virtual environment if needed
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate venv
call .venv\Scripts\activate.bat

REM Install dependencies
if not exist ".venv\.deps_installed" (
    echo Installing dependencies...
    pip install -q -e ".[dev,frontend]"
    echo. > .venv\.deps_installed
)

echo.
echo Starting services...
echo   API:      http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo   Frontend: http://localhost:8501
echo.
echo Press Ctrl+C to stop all services.
echo.

REM Start API in background
start /b uvicorn api.main:app --host 0.0.0.0 --port 8000

REM Start Streamlit in background
start /b streamlit run frontend/app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false

REM Open browser
timeout /t 3 /nobreak >nul
start http://localhost:8501

REM Wait
echo Services are running. Press Ctrl+C to stop.
pause
