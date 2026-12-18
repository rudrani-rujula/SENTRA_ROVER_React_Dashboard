
@echo off
setlocal
title SENTRA ROVER - Complete System Launcher
color 0B

cd /d "%~dp0"

echo.
echo ==================================================
echo             SENTRA ROVER SYSTEM
echo                 INITIALIZING
echo ==================================================
echo.

:: ==========================================
:: 1. CHECK PROJECT STRUCTURE
:: ==========================================

echo [1/6] Checking project structure...

if not exist "package.json" (
    echo ERROR: package.json is missing.
    goto ERROR
)

if not exist "src\App.jsx" (
    echo ERROR: src\App.jsx is missing.
    goto ERROR
)

if not exist "backend\main.py" (
    echo ERROR: backend\main.py is missing.
    goto ERROR
)

if not exist "backend\venv314\Scripts\python.exe" (
    echo ERROR: Python virtual environment is missing.
    goto ERROR
)

echo Project files found.

:: ==========================================
:: 2. CHECK NODE AND NPM
:: ==========================================

echo.
echo [2/6] Checking Node.js and npm...

where node >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH.
    goto ERROR
)

where npm >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm is not installed or not in PATH.
    goto ERROR
)

node --version
call npm --version

:: ==========================================
:: 3. CHECK FRONTEND DEPENDENCIES
:: ==========================================

echo.
echo [3/6] Checking frontend dependencies...

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install

    if errorlevel 1 (
        echo ERROR: Frontend dependency installation failed.
        goto ERROR
    )
)

:: ==========================================
:: 4. CHECK BACKEND PYTHON MODULES
:: ==========================================

echo.
echo [4/6] Checking backend Python modules...

"backend\venv314\Scripts\python.exe" -m py_compile "backend\main.py"

if errorlevel 1 (
    echo ERROR: Backend main.py has a Python syntax error.
    goto ERROR
)

echo Backend entry point passed syntax check.

:: ==========================================
:: 5. START FLASK BACKEND
:: ==========================================

echo.
echo [5/6] Starting Flask backend...
echo.

start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "call venv314\Scripts\activate.bat && python main.py"

:: Allow backend initialization
timeout /t 4 /nobreak >nul

:: ==========================================
:: 6. START REACT FRONTEND
:: ==========================================

echo.
echo [6/6] Starting React frontend...
echo.

start "SENTRA ROVER FRONTEND" /D "%~dp0" cmd /k "npm run dev"

:: ==========================================
:: LAUNCH SUMMARY
:: ==========================================

echo.
echo ==================================================
echo             SENTRA ROVER LAUNCHING
echo ==================================================
echo.
echo BACKEND:
echo http://127.0.0.1:5000
echo.
echo FRONTEND:
echo http://localhost:5173
echo.
echo BACKEND MODULES
echo - Driver Monitoring
echo - Road Camera and YOLO Detection
echo - Object Tracking
echo - Distance Estimation
echo - Distance Stability
echo - Camera Calibration
echo - Distance Validation
echo.
echo DASHBOARD MODULES
echo - Overview
echo - Driver Monitoring
echo - Alcohol Monitoring
echo - Road Safety
echo - Emergency Center
echo - Analytics and Reports
echo - Distance Validation
echo - Distance Stability
echo.
echo IMPORTANT:
echo Keep both terminal windows open.
echo Backend and frontend run independently.
echo Close their windows to stop the services.
echo ==================================================
echo.

pause
exit /b 0

:: ==========================================
:: ERROR HANDLER
:: ==========================================

:ERROR
echo.
echo ==================================================
echo STARTUP FAILED
echo Please check the error shown above.
echo ==================================================
echo.
pause
exit /b 1
