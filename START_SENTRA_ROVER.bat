
@echo off
title SENTRA ROVER - Complete System Launcher
color 0B

echo.
echo ==================================================
echo             SENTRA ROVER SYSTEM
echo                STARTING UP
echo ==================================================
echo.

cd /d "%~dp0"

:: ------------------------------------------
:: CHECK 1: PROJECT FILES
:: ------------------------------------------

echo [CHECK] Checking project files...

if not exist "%~dp0package.json" (
    echo.
    echo ERROR: package.json not found!
    echo Please check the project folder.
    pause
    exit /b 1
)

if not exist "%~dp0backend\main.py" (
    echo.
    echo ERROR: backend\main.py not found!
    pause
    exit /b 1
)

if not exist "%~dp0backend\venv314\Scripts\activate.bat" (
    echo.
    echo ERROR: Python virtual environment not found!
    echo Expected: backend\venv314
    pause
    exit /b 1
)

:: ------------------------------------------
:: CHECK 2: NODE.JS AND NPM
:: ------------------------------------------

echo [CHECK] Checking Node.js and npm...

where npm >nul 2>&1

if errorlevel 1 (
    echo.
    echo ERROR: npm is not installed or not in PATH.
    pause
    exit /b 1
)

:: ------------------------------------------
:: CHECK 3: FRONTEND DEPENDENCIES
:: ------------------------------------------

if not exist "%~dp0node_modules" (
    echo.
    echo Installing frontend dependencies...
    call npm install

    if errorlevel 1 (
        echo.
        echo ERROR: npm install failed!
        pause
        exit /b 1
    )
)

:: ------------------------------------------
:: START 1: FLASK BACKEND
:: ------------------------------------------

echo.
echo [1/2] Starting SENTRA ROVER Backend...
echo.

start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "call venv314\Scripts\activate.bat && python main.py"

:: Give Flask time to initialize
timeout /t 4 /nobreak >nul

:: ------------------------------------------
:: START 2: REACT FRONTEND
:: ------------------------------------------

echo.
echo [2/2] Starting SENTRA ROVER Frontend...
echo.

start "SENTRA ROVER FRONTEND" /D "%~dp0" cmd /k "npm run dev"

:: ------------------------------------------
:: SYSTEM INFORMATION
:: ------------------------------------------

echo.
echo ==================================================
echo          SENTRA ROVER IS LAUNCHING
echo ==================================================
echo.
echo BACKEND:
echo http://127.0.0.1:5000
echo.
echo FRONTEND:
echo http://localhost:5173
echo.
echo MODULES SERVED THROUGH THE BACKEND:
echo - Driver Monitoring
echo - Road Camera and YOLO Detection
echo - Object Tracking
echo - Distance Estimation
echo - Distance Stability
echo - Camera Calibration
echo - Distance Validation API
echo.
echo FRONTEND DASHBOARD:
echo - Overview
echo - Driver Monitoring
echo - Alcohol Monitoring
echo - Road Safety
echo - Emergency Center
echo - Analytics and Reports
echo - Distance Validation
echo - Distance Stability
echo.
echo Keep both terminal windows open.
echo Close them to stop their respective services.
echo ==================================================
echo.

pause
