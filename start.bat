@echo off
cd /d %~dp0backend
echo Starting backend...
start "Backend" cmd /k "D:\Miniconda\envs\ticket-agent\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
cd /d %~dp0frontend
echo Starting frontend...
start "Frontend" cmd /k "npm run dev"
echo.
echo Services starting:
echo   Backend: http://localhost:8000
echo   Frontend: http://localhost:5173
pause
