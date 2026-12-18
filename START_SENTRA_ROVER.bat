@echo off
setlocal EnableExtensions
title SENTRA ROVER - ONE CLICK LAUNCHER
color 0B

cd /d "%~dp0"

echo.
echo ==================================================
echo             SENTRA ROVER
echo          ONE CLICK STARTUP SYSTEM
echo ==================================================
echo.

:: STEP 1 - CHECK PROJECT FILES

echo [1/6] Checking project files...

if not exist "package.json" goto ERROR_PACKAGE
if not exist "src\App.jsx" goto ERROR_APP
if not exist "backend\main.py" goto ERROR_BACKEND
if not exist "backend\venv314\Scripts\python.exe" goto ERROR_PYTHON

echo Project files verified.

:: STEP 2 - CHECK NODE AND NPM

echo.
echo [2/6] Checking Node.js and npm...

where node >nul 2>&1
if errorlevel 1 goto ERROR_NODE

where npm >nul 2>&1
if errorlevel 1 goto ERROR_NPM

:: STEP 3 - CHECK FRONTEND DEPENDENCIES

echo.
echo [3/6] Checking frontend dependencies...

if not exist "node_modules" (
    echo Installing frontend packages...
    call npm install
    if errorlevel 1 goto ERROR_INSTALL
)

:: STEP 4 - CHECK BACKEND

echo.
echo [4/6] Checking Flask backend...

"backend\venv314\Scripts\python.exe" -m py_compile "backend\main.py"
if errorlevel 1 goto ERROR_COMPILE

:: STEP 5 - START BACKEND

echo.
echo [5/6] Starting Flask backend...

start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "call venv314\Scripts\activate.bat && python main.py"

echo Waiting for backend...
timeout /t 5 /nobreak >nul

:: STEP 6 - START FRONTEND

echo.
echo [6/6] Starting React frontend...

start "SENTRA ROVER FRONTEND" /D "%~dp0" cmd /k "npm run dev"

echo Waiting for frontend...
timeout /t 5 /nobreak >nul

:: OPEN DASHBOARD

echo.
echo Opening SENTRA ROVER dashboard...

start "" "http://localhost:5173"

echo.
echo ==================================================
echo           SENTRA ROVER LAUNCHED
echo ==================================================
echo.
echo Dashboard: http://localhost:5173
echo Backend:   http://127.0.0.1:5000
echo.
echo Keep both terminal windows open.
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
echo ERROR: Python virtual environment not found.
goto FAILED

:ERROR_NODE
echo ERROR: Node.js not installed.
goto FAILED

:ERROR_NPM
echo ERROR: npm not installed.
goto FAILED

:ERROR_INSTALL
echo ERROR: npm installation failed.
goto FAILED

:ERROR_COMPILE
echo ERROR: Backend syntax check failed.
goto FAILED

:FAILED
echo.
echo SENTRA ROVER STARTUP FAILED.
echo Please check the error above.
pause
exit /b 1