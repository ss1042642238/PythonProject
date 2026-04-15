@echo off
title XHS Auto System

echo ============================================================
echo    Xiaohongshu Automation System
echo ============================================================
echo.

REM Check MySQL
echo [1/3] Checking MySQL...
netstat -an | findstr ":3306"
if errorlevel 1 (
    echo     MySQL not running, starting...
    start "MySQL" "D:\Program Files\mysql-8.0.40-winx64\bin\mysqld.exe" --datadir="D:\mysql_data" --console
    echo     Waiting 5s...
    ping -n 6 127.0.0.1 >nul
)

echo [2/3] Waiting...
ping -n 3 127.0.0.1 >nul

REM Run main program
echo [3/3] Starting main.py...
echo.

cd /d "%~dp0"
python main.py

echo.
echo Done! Press any key to exit...
pause >nul
