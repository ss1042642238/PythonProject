@echo off
title Lucky Draw Software

echo.
echo ========================================
echo        Lucky Draw Software
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Checking Python environment...
python --version
if errorlevel 1 (
    echo.
    echo Error: Python not found
    echo Please install Python 3.7 or higher
    pause
    exit /b 1
)

echo.
echo [2/2] Checking PyQt5...
python -c "import PyQt5" 2>nul
if errorlevel 1 (
    echo.
    echo PyQt5 not installed, installing...
    pip install PyQt5
    if errorlevel 1 (
        echo.
        echo Failed to install PyQt5
        echo Please run: pip install PyQt5
        pause
        exit /b 1
    )
)

echo.
echo Environment check complete
echo.
echo Starting Lucky Draw software...
echo.

python lucky_draw.py

if errorlevel 1 (
    echo.
    echo Program exited with error
    pause
)
