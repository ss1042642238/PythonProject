@echo off
chcp 65001 >nul
title 股票量化交易软件

echo.
echo ========================================
echo    股票量化交易软件 - GUI界面
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到Python环境
    pause
    exit /b 1
)

echo.
echo [2/2] 启动GUI界面...
echo.

python main.py

if errorlevel 1 (
    echo.
    echo 程序异常退出
    pause
)
