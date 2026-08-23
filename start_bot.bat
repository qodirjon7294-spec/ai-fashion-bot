@echo off
chcp 65001 > nul
title MODA & STYLE — AI Telegram Bot
echo ========================================================
echo    MODA & STYLE — AI Kiyim Do'koni Telegram Boti
echo ========================================================
echo.
echo Bot ishga tushirilmoqda...
python main.py
if %errorlevel% neq 0 (
    echo.
    echo Xatolik yuz berdi! Iltimos, Python va kutubxonalar o'rnatilganligini tekshiring.
    pause
)
pause