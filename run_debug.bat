@echo off
setlocal EnableExtensions

cd /d "%~dp0"

echo ==========================================
echo   Afraz Polymer Instagram Panel (Debug)
echo ==========================================
echo.

REM If you have black/white browser screen on Windows 7, uncomment the next line:
REM set "IG_DASHBOARD_SOFTWARE_GL=1"

set "PYTHON_EXE="

if exist "venv\Scripts\python.exe" (
    set "PYTHON_EXE=venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        set "PYTHON_EXE=python"
    ) else (
        where py >nul 2>nul
        if %errorlevel%==0 (
            set "PYTHON_EXE=py -3"
        )
    )
)

if not defined PYTHON_EXE (
    echo [ERROR] Python was not found.
    echo Please run install.bat first, or install Python.
    echo.
    pause
    exit /b 1
)

echo [INFO] Running with: %PYTHON_EXE%
%PYTHON_EXE% main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Program exited with an error.
    echo If dependencies are missing, run install.bat first.
    echo.
    pause
    exit /b 1
)

pause
