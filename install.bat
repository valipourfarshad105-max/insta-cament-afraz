@echo off
setlocal EnableExtensions EnableDelayedExpansion

cd /d "%~dp0"

echo ==========================================
echo   Instagram Dashboard - Installer
echo ==========================================
echo.

set "PYTHON_CMD="

where python >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    where py >nul 2>nul
    if %errorlevel%==0 (
        set "PYTHON_CMD=py -3"
    )
)

if not defined PYTHON_CMD (
    echo [ERROR] Python was not found.
    echo Please install Python and make sure "Add Python to PATH" is enabled.
    echo Recommended for Windows 7: Python 3.8.10
    echo Recommended for Windows 8/10/11: Python 3.10 or 3.11
    echo.
    echo Download: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [INFO] Python command: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

if not exist "venv\Scripts\python.exe" (
    echo [INFO] Creating virtual environment...
    %PYTHON_CMD% -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        echo.
        pause
        exit /b 1
    )
)

echo [INFO] Upgrading pip...
venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 (
    echo [WARN] pip upgrade failed. Continuing...
)

echo.
echo [INFO] Installing requirements...
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install requirements.
    echo If you are on Windows 7, make sure Python 3.8 is installed.
    echo Also check your internet connection.
    echo.
    pause
    exit /b 1
)

echo.
echo [OK] Installation completed successfully.
echo Run run.bat to start the program.
echo.
pause
