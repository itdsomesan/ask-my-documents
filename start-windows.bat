@echo off
cd /d "%~dp0"
set PY=py -3
py -3 --version >nul 2>&1 || set PY=python
%PY% --version >nul 2>&1 || (echo Python is missing. Install it from python.org, then open this file again. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe %PY% -m venv .venv
.venv\Scripts\python -c "import pypdf" >nul 2>&1 || .venv\Scripts\python -m pip install --quiet pypdf
.venv\Scripts\python app.py
if errorlevel 1 if not defined NO_BROWSER pause
