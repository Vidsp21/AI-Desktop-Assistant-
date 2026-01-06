@echo off
REM AI Desktop Assistant - Startup Script
REM This script activates the virtual environment and runs the assistant

echo.
echo ========================================
echo    AI Desktop Assistant - Starting
echo ========================================
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if activation was successful
if errorlevel 1 (
    echo ERROR: Could not activate virtual environment
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Run the assistant
echo Starting AI Desktop Assistant...
echo.
python main.py %*

REM Deactivate when done
deactivate

pause
