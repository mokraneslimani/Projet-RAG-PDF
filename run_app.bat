@echo off
cd /d "%~dp0"
call .venv\Scripts\activate
start "" cmd /k "cd /d %~dp0 && call .venv\Scripts\activate && uvicorn app_fastapi:app --reload"
timeout /t 5 /nobreak >nul
start "" http://127.0.0.1:8000
pause
