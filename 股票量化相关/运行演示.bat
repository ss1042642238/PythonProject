@echo off
chcp 65001 >nul
title 股票量化交易软件 - 功能演示

echo.
echo ========================================
echo    股票量化交易软件 - 功能演示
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
echo [2/2] 运行功能演示...
echo.

python demo.py

if errorlevel 1 (
    echo.
    echo 演示运行出错
    pause
) else (
    echo.
    echo 演示完成
    pause
)
