@echo off
title SENTRA ROVER - One Click Launcher

echo.
echo ======================================
echo       SENTRA ROVER STARTING
echo ======================================
echo.

cd /d "%~dp0"

echo [1/2] Starting Flask Backend...

start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "call venv314\Scripts\activate.bat && python main.py"

timeout /t 3 /nobreak >nul

echo [2/2] Starting React Frontend...

start "SENTRA ROVER FRONTEND" /D "%~dp0" cmd /k "npm run dev"

echo.
echo ======================================
echo   BACKEND AND FRONTEND LAUNCHING
echo ======================================
echo.
pause