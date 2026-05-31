@echo off
chcp 65001 >nul 2>nul
title POS System - Install

echo ==============================
echo   Installing dependencies...
echo ==============================
echo.

echo [1/2] Installing Python backend...
cd /d "%~dp0backend"
pip install -r requirements.txt
echo.

echo [2/2] Installing frontend...
cd /d "%~dp0frontend"
call npm install
echo.

echo ==============================
echo   Done! Run start.bat next.
echo ==============================
pause
