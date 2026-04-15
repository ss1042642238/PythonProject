@echo off
chcp 65001 >nul
title 安装依赖包

echo.
echo ========================================
echo    安装股票量化交易软件依赖包
echo ========================================
echo.

cd /d "%~dp0"

echo 正在安装依赖包...
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo 错误: 依赖包安装失败
    echo 请检查网络连接或尝试使用国内镜像源:
    echo   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    pause
    exit /b 1
) else (
    echo.
    echo ========================================
    echo    依赖包安装完成!
    echo ========================================
    echo.
    echo 现在可以运行以下命令:
    echo   - 运行"启动GUI.bat"打开图形界面
    echo   - 运行"运行演示.bat"查看功能演示
    echo.
    pause
)
