@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo              AI OFFICE
echo ========================================

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher not found. Install Python 3.11 or newer.
  pause
  exit /b 1
)
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js not found. Install Node.js 20 or newer.
  pause
  exit /b 1
)
where npm >nul 2>nul
if errorlevel 1 (
  echo npm not found. Reinstall Node.js with npm included.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating Python environment...
  py -3 -m venv .venv
  if errorlevel 1 goto failed
)
call ".venv\Scripts\activate.bat"
echo Installing or checking backend dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 goto failed

if not exist "frontend\node_modules" (
  echo Installing frontend dependencies...
  pushd frontend
  call npm install
  if errorlevel 1 (popd & goto failed)
  popd
)

start "AI Office API" cmd /k "cd /d "%~dp0" && call .venv\Scripts\activate.bat && uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"
start "AI Office Web" cmd /k "cd /d "%~dp0frontend" && npm run dev"
echo.
echo AI Office is starting. The browser will open in a few seconds.
echo Make sure Ollama is running and the configured model is installed.
timeout /t 4 >nul
start "" "http://127.0.0.1:5173"
exit /b 0

:failed
echo.
echo Startup failed. Read the error above, fix the missing dependency, and try again.
pause
exit /b 1
