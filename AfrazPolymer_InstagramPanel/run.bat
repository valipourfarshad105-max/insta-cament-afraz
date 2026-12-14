@echo off
setlocal EnableExtensions
cd /d "%~dp0"

REM Use silent VBS launcher if available (no console window flash from python).
if exist "%~dp0Run_Silent.vbs" (
    wscript //nologo "%~dp0Run_Silent.vbs"
    exit /b 0
)

REM Fallback: launch directly
set "PYTHONW_EXE="
if exist "venv\Scripts\pythonw.exe" set "PYTHONW_EXE=venv\Scripts\pythonw.exe"
if not defined PYTHONW_EXE where pythonw >nul 2>nul set "PYTHONW_EXE=pythonw"

if defined PYTHONW_EXE (
    start "" "%PYTHONW_EXE%" "%~dp0main.py"
    exit /b 0
)

echo [ERROR] Python was not found.
echo Please run install.bat first, or install Python.
echo.
pause
exit /b 1
