@echo off
REM ------------------------------------------------------------
REM  F1 Championship Management System - Windows launcher
REM  Just DOUBLE-CLICK this file to start the program.
REM ------------------------------------------------------------
cd /d "%~dp0"
python -c "import mysql.connector" 2>nul || (
    echo Setting up for the first time, please wait...
    python -m pip install --quiet mysql-connector-python
)
python main.py
echo.
pause
