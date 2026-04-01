@echo off
REM Smart Agriculture & Leaf Disease Detection System - Startup Script for Windows

echo.
echo ==========================================
echo 🌿 Smart Agriculture & Leaf Disease
echo ==========================================
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update requirements
echo Checking dependencies...
pip install -q -r requirements.txt

REM Clear any previous server instances
echo Clearing previous server instances...
taskkill /F /IM uvicorn.exe 2>nul || echo No existing process found

timeout /t 1 /nobreak

REM Start the application
echo.
echo Starting application...
echo.
echo To access the app, open your browser to:
echo http://localhost:8001
echo.
echo API Documentation:
echo http://localhost:8001/docs
echo.
echo Press CTRL+C to stop the server
echo.

uvicorn app_unified:app --reload --host 0.0.0.0 --port 8001
pause
