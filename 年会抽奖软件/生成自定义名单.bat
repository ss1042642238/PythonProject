@echo off
chcp 65001 >nul
title 自定义名单生成器

echo.
echo ========================================
echo      自定义名单生成器
echo ========================================
echo.
echo 此工具可帮助您快速生成自定义名单代码
echo.

python customize_names.py

echo.
pause
