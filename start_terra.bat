@echo off
title TERRA AI Control Center
color 0B
echo ========================================================
echo       TERRA AI - ALL-IN-ONE SYSTEM LAUNCHER
echo ========================================================
echo.
echo Starting FastAPI Backend and React Dashboard...
if exist "C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe" (
    "C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe" start_terra.py
) else (
    python start_terra.py
)
pause
