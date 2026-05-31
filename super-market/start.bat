@echo off
chcp 65001 >nul 2>nul
title POS System

echo ==============================
echo   Starting POS System...
echo ==============================
echo.

echo [1/2] Starting backend...
cd /d "%~dp0backend"
start "POS-Backend" cmd /c "python app.py"

timeout /t 3 /nobreak >nul

echo [2/2] Starting frontend...
cd /d "%~dp0frontend"
start "POS-Frontend" cmd /c "npm run dev"

echo.
echo ==============================
echo   Backend: http://127.0.0.1:5000
echo   Frontend: http://localhost:5173
echo ==============================
echo.
pause
