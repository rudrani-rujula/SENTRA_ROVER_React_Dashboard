@echo off
setlocal
title SENTRA ROVER - SYSTEM LAUNCHER
color 0B

cd /d "%~dp0"

echo.
echo ==========================================
echo        SENTRA ROVER SYSTEM
echo ==========================================
echo.

:: CHECK PROJECT FILES

if not exist "package.json" (
    echo ERROR: package.json not found.
    pause
    exit /b 1
)

if not exist "backend\main.py" (
    echo ERROR: backend\main.py not found.
    pause
    exit /b 1
)

if not exist "backend\venv314\Scripts\python.exe" (
    echo ERROR: Python virtual environment not found.
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js or npm is not installed.
    pause
    exit /b 1
)

:: INSTALL FRONTEND DEPENDENCIES IF NEEDED

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
    if errorlevel 1 (
        echo ERROR: npm install failed.
        pause
        exit /b 1
    )
)

:: CHECK WHETHER BACKEND IS ALREADY RUNNING

powershell -NoProfile -Command "try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:5000/api/camera/status' -TimeoutSec 2; exit 0 } catch { exit 1 }"

if errorlevel 1 (
    echo Starting Flask backend...
    start "SENTRA ROVER BACKEND" /D "%~dp0backend" cmd /k "call venv314\Scripts\activate.bat && python main.py"
) else (
    echo Flask backend is already running.
)

:: WAIT FOR BACKEND

echo Waiting for Flask backend...

powershell -NoProfile -Command "$ok=$false; for($i=0;$i -lt 30;$i++){try{$r=Invoke-WebRequest -Uri 'http://127.0.0.1:5000/api/camera/status' -TimeoutSec 2; if($r.StatusCode -eq 200){$ok=$true;break}}catch{}; Start-Sleep -Seconds 1}; if(-not $ok){exit 1}"

if errorlevel 1 (
    echo ERROR: Flask backend did not become ready.
    echo Check the SENTRA ROVER BACKEND terminal.
    pause
    exit /b 1
)

:: START REACT FRONTEND

echo Starting React frontend...

powershell -NoProfile -Command "try { Invoke-WebRequest -Uri 'http://localhost:5173' -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }"

if errorlevel 1 (
    start "SENTRA ROVER FRONTEND" /D "%~dp0" cmd /k "npm run dev -- --host 127.0.0.1"
)

:: WAIT FOR FRONTEND

echo Waiting for React frontend...

powershell -NoProfile -Command "$ok=$false; for($i=0;$i -lt 30;$i++){try{$r=Invoke-WebRequest -Uri 'http://localhost:5173' -TimeoutSec 2; if($r.StatusCode -eq 200){$ok=$true;break}}catch{}; Start-Sleep -Seconds 1}; if(-not $ok){exit 1}"

if errorlevel 1 (
    echo ERROR: React frontend did not become ready.
    pause
    exit /b 1
)

:: OPEN DASHBOARD

echo.
echo ==========================================
echo       SENTRA ROVER IS READY
echo ==========================================
echo.
echo Backend:  http://127.0.0.1:5000
echo Frontend: http://localhost:5173
echo.
echo Open the dashboard and start camera pages.
echo Keep both terminal windows open.
echo ==========================================

start "" "http://localhost:5173"

pause