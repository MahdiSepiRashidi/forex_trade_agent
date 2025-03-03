@echo off
REM Activate the Python virtual environment
call .venv\Scripts\activate.bat

REM Start a PowerShell window to tail the log file from now on (showing only new lines)
start powershell -NoExit -Command "Get-Content logs\app.log -Tail 0 -Wait"

REM Run your Python script
python -u app\main.py