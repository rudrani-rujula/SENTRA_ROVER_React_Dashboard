@echo off
setlocal EnableExtensions
title SENTRA ROVER - ONE CLICK STARTUP
color 0B

cd /d "%~dp0"

echo.
echo ==========================================
echo          SENTRA ROVER SYSTEM
echo             STARTING UP
echo ==========================================
echo.

:: CHECK PROJECT FILES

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

:: CHECK FRONTEND DEPENDENCIES

echo.
echo [2/5] Checking React dependencies...

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
    if errorlevel 1 goto ERROR_NPM_INSTALL
)

:: CHECK BACKEND

echo.
echo [3/5] Checking Flask backend...

curl.exe -fsS http://127.0.0.1:5000/api/camera/status >nul 2>&1

if errorlevel 1 (
    echo Starting Flask backend...
    start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "call venv314\Scripts\activate.bat && python main.py"
) else (
    echo Flask backend is already running.
)

:: WAIT FOR BACKEND

echo Waiting for Flask...

set "TRIES=0"

:WAIT_BACKEND
curl.exe -fsS http://127.0.0.1:5000/api/camera/status >nul 2>&1

if not errorlevel 1 goto BACKEND_READY

set /a TRIES+=1

if %TRIES% GEQ 30 goto ERROR_BACKEND_START

timeout /t 1 /nobreak >nul
goto WAIT_BACKEND

:BACKEND_READY

echo Flask backend connected successfully.

:: START FRONTEND

echo.
echo [4/5] Starting React frontend...

curl.exe -fsS http://localhost:5173 >nul 2>&1

if errorlevel 1 (
    start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k ""venv314\Scripts\python.exe" main.py"
) else (
    echo React frontend is already running.
)

:: WAIT FOR FRONTEND

echo Waiting for React...

set "TRIES=0"

:WAIT_FRONTEND
curl.exe -fsS http://localhost:5173 >nul 2>&1

if not errorlevel 1 goto FRONTEND_READY

set /a TRIES+=1

if %TRIES% GEQ 30 goto ERROR_FRONTEND_START

timeout /t 1 /nobreak >nul
goto WAIT_FRONTEND

:FRONTEND_READY

echo React frontend connected successfully.

:: OPEN DASHBOARD

echo.
echo [5/5] Opening SENTRA ROVER...

start "" "http://localhost:5173"

echo.
echo ==========================================
echo        SENTRA ROVER IS READY
echo ==========================================
echo.
echo Backend:  http://127.0.0.1:5000
echo Frontend: http://localhost:5173
echo.
echo Open the camera pages to start monitoring.
echo Keep both terminal windows open.
echo ==========================================
echo.

pause
exit /b 0

:: ERROR HANDLING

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
echo ERROR: npm not found. Install Node.js.
goto FAILED

:ERROR_CURL
echo ERROR: Windows curl.exe not found.
goto FAILED

:ERROR_NPM_INSTALL
echo ERROR: Frontend dependency installation failed.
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