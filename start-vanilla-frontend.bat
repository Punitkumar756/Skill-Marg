@echo off
echo ======================================
echo   Acharya Frontend - Starting Server
echo ======================================
echo.
echo Starting web server at http://localhost:3000
echo Press Ctrl+C to stop the server
echo.

cd /d "%~dp0web"
python -m http.server 3000
