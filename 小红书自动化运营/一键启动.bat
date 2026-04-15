@echo off
chcp 65001
title 小红书自动化运营系统

echo ============================================================
echo    小红书自动化运营系统 - 职场成长赛道
echo ============================================================
echo.

REM 检查 MySQL 是否运行
echo [1/3] 检查 MySQL...
netstat -an | findstr ":3306"
if errorlevel 1 (
    echo     MySQL 未运行，正在启动...
    start "MySQL" "D:\Program Files\mysql-8.0.40-winx64\bin\mysqld.exe" --datadir="D:\mysql_data" --console
    echo     等待 MySQL 启动（5秒）...
    ping -n 6 127.0.0.1 >nul
)

echo [2/3] 等待服务就绪...
ping -n 3 127.0.0.1 >nul

REM 运行主程序
echo [3/3] 启动主程序...
echo.

REM 进入脚本所在目录
cd /d "%~dp0"

REM 运行 Python
python main.py

echo.
echo 程序已退出，按任意键关闭...
pause
