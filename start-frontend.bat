@echo off
REM Acharya Frontend Launcher
REM This script starts a simple HTTP server for the frontend

echo.
echo ==========================================
echo   Acharya AI Career Mentor - Frontend
echo ==========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo Starting frontend server on http://localhost:8080
echo.
echo Frontend will open automatically in your browser...
echo Press Ctrl+C to stop the server
echo.
echo ==========================================
echo.

REM Start Python HTTP server in the frontend directory
cd /d "%~dp0frontend"
start http://localhost:8080
python -m http.server 8080
