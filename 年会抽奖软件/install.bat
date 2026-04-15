@echo off
title Install Dependencies

echo.
echo ========================================
echo      Install Dependencies
echo ========================================
echo.

cd /d "%~dp0"

echo Installing PyQt5...
echo.

pip install PyQt5

if errorlevel 1 (
    echo.
    echo Failed to install dependencies
    echo Please try: pip install PyQt5
    pause
    exit /b 1
) else (
    echo.
    echo ========================================
    echo    Installation Complete!
    echo ========================================
    echo.
    echo You can now run:
    echo   - Double-click start.bat to run the GUI
    echo   - Or run: python lucky_draw.py
    echo.
    pause
)
