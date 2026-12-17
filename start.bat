@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
echo Preparing the warehouse. First launch creates a year of data.
echo Leave this window open. Press Ctrl+C to stop.
.venv\Scripts\python.exe launch.py
:fail
pause
