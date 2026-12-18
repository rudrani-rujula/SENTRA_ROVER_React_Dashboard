@echo off
setlocal EnableExtensions
title SENTRA ROVER - ONE CLICK STARTUP
color 0B

cd /d "%~dp0"

echo.
echo ==================================================
echo              SENTRA ROVER SYSTEM
echo                 STARTING UP
echo ==================================================
echo.

:: ==========================================
:: STEP 1 - CHECK PROJECT FILES
:: ==========================================

echo [1/5] Checking project files...

if not exist "package.json" goto ERROR_PACKAGE
if not exist "src\App.jsx" goto ERROR_APP
if not exist "backend\main.py" goto ERROR_BACKEND
if not exist "backend\venv314\Scripts\python.exe" goto ERROR_PYTHON

where npm >nul 2>&1
if errorlevel 1 goto ERROR_NPM

where curl.exe >nul 2>&1
if errorlevel 1 goto ERROR_CURL

echo All project files found.

:: ==========================================
:: STEP 2 - CHECK REACT DEPENDENCIES
:: ==========================================

echo.
echo [2/5] Checking React dependencies...

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
    if errorlevel 1 goto ERROR_NPM_INSTALL
)

:: ==========================================
:: STEP 3 - START FLASK BACKEND
:: ==========================================

echo.
echo [3/5] Checking Flask backend...

curl.exe -fsS http://127.0.0.1:5000/api/camera/status >nul 2>&1

if errorlevel 1 (
    echo Starting Flask backend...

    start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "set PYTHONPATH=%~dp0;%~dp0backend&& venv314\Scripts\python.exe main.py"
) else (
    echo Flask backend is already running.
)

:: ==========================================
:: WAIT FOR FLASK BACKEND
:: ==========================================

echo.
echo Waiting for Flask backend...

set "TRIES=0"

:WAIT_BACKEND

curl.exe -fsS http://127.0.0.1:5000/api/camera/status >nul 2>&1

if not errorlevel 1 goto BACKEND_READY

set /a TRIES+=1

if %TRIES% GEQ 60 goto ERROR_BACKEND_START

timeout /t 1 /nobreak >nul
goto WAIT_BACKEND

:BACKEND_READY

echo Flask backend connected successfully!

:: ==========================================
:: STEP 4 - START REACT FRONTEND
:: ==========================================

echo.
echo [4/5] Checking React frontend...

curl.exe -fsS http://localhost:5173 >nul 2>&1

if errorlevel 1 (
    echo Starting React frontend...

    start "SENTRA ROVER FRONTEND" /D "%~dp0" cmd /k "npm run dev -- --host 127.0.0.1"
) else (
    echo React frontend is already running.
)

:: ==========================================
:: WAIT FOR REACT
:: ==========================================

echo.
echo Waiting for React frontend...

set "TRIES=0"

:WAIT_FRONTEND

curl.exe -fsS http://localhost:5173 >nul 2>&1

if not errorlevel 1 goto FRONTEND_READY

set /a TRIES+=1

if %TRIES% GEQ 60 goto ERROR_FRONTEND_START

timeout /t 1 /nobreak >nul
goto WAIT_FRONTEND

:FRONTEND_READY

echo React frontend connected successfully!

:: ==========================================
:: STEP 5 - OPEN DASHBOARD
:: ==========================================

echo.
echo [5/5] Opening SENTRA ROVER dashboard...

start "" "http://localhost:5173"

echo.
echo ==================================================
echo              SENTRA ROVER IS READY
echo ==================================================
echo.
echo BACKEND:  http://127.0.0.1:5000
echo FRONTEND: http://localhost:5173
echo.
echo Open the camera pages to start monitoring.
echo Keep both terminal windows open.
echo ==================================================
echo.

pause
exit /b 0

:: ==========================================
:: ERROR HANDLING
:: ==========================================

:ERROR_PACKAGE
echo ERROR: package.json not found.
goto FAILED

:ERROR_APP
echo ERROR: src\App.jsx not found.
goto FAILED

:ERROR_BACKEND
echo ERROR: backend\main.py not found.
goto FAILED

:ERROR_PYTHON
echo ERROR: Python environment not found.
goto FAILED

:ERROR_NPM
echo ERROR: npm not found.
goto FAILED

:ERROR_CURL
echo ERROR: curl.exe not found.
goto FAILED

:ERROR_NPM_INSTALL
echo ERROR: npm install failed.
goto FAILED

:ERROR_BACKEND_START
echo ERROR: Flask backend did not start.
echo Check the backend terminal.
goto FAILED

:ERROR_FRONTEND_START
echo ERROR: React frontend did not start.
echo Check the frontend terminal.
goto FAILED

:FAILED
echo.
echo SENTRA ROVER STARTUP FAILED.
pause
exit /b 1