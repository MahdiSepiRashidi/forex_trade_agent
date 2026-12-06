@echo off
REM Ensure the log file exists before tailing it
if not exist logs mkdir logs
if not exist logs\app.log type nul > logs\app.log

REM Activate the Python virtual environment
call .venv\Scripts\activate.bat

REM Start a PowerShell window to tail the log file from now on (showing only new lines)
start powershell -NoExit -Command "Get-Content logs\app.log -Tail 0 -Wait"

REM Run your Python script
python -u app\main.py
