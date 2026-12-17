@echo off
cd /d "%~dp0"

py -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install requirements.
    pause
    exit /b 1
)

start "" pyw main.py
exit
