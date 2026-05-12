@echo off
echo ================================================
echo   Postlight - Modern API Testing Tool
echo ================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if Node.js is available
node --version >nul 2>&1
if errorlevel 1 (
    echo Node.js is not installed or not in PATH!
    echo Please install Node.js 18+ from https://nodejs.org
    pause
    exit /b 1
)

REM Install Python dependencies if needed
echo Checking Python dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing Python dependencies...
    pip install -r postlight\backend\requirements.txt
)

REM Install Node dependencies if needed
if not exist "postlight\frontend\node_modules" (
    echo Installing frontend dependencies...
    cd postlight\frontend
    call npm install
    cd ..\..
)

echo.
echo Starting Postlight...
python start.py
