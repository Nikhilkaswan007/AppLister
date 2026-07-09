@echo off
title AppLister Launcher
echo ===================================================
echo             STARTING APPLISTER UTILITY             
echo ===================================================
echo.

echo Checking for Python...
python --version
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Python is not installed or not in your system PATH.
    echo.
    pause
    exit /b
)

echo.
echo Starting AppLister GUI...
python app_lister.py

echo.
echo ===================================================
echo Launch process ended.
echo ===================================================
pause
