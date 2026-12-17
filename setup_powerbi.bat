@echo off
cd /d "%~dp0"
python powerbi.py || goto failed
start "" "PowerBI\Operations.pbip"
exit /b
:failed
pause
