@echo off
setlocal EnableExtensions

cd /d "%~dp0"

echo ==========================================
echo   Build Windows EXE (PyInstaller)
echo ==========================================
echo.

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
    echo Please run install.bat first.
    pause
    exit /b 1
)

echo [INFO] Using Python: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

echo [INFO] Installing PyInstaller...
%PYTHON_EXE% -m pip install --upgrade pip
%PYTHON_EXE% -m pip install pyinstaller
if errorlevel 1 (
    echo [ERROR] Failed to install PyInstaller.
    pause
    exit /b 1
)

echo.
echo [INFO] Building EXE (onedir)...
%PYTHON_EXE% -m PyInstaller --noconfirm --clean --windowed ^
  --name "AfrazPolymer_InstagramPanel" ^
  --icon "assets\app_icon.ico" ^
  --add-data "assets;assets" ^
  --collect-all PyQt5.QtWebEngineWidgets ^
  --collect-all PyQt5.QtWebEngineCore ^
  --hidden-import PyQt5.QtWebEngineWidgets ^
  --hidden-import PyQt5.QtWebEngineCore ^
  main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed.
    pause
    exit /b 1
)

echo.
echo [OK] Build completed.
echo Output folder: dist\AfrazPolymer_InstagramPanel\
echo Run: dist\AfrazPolymer_InstagramPanel\AfrazPolymer_InstagramPanel.exe
echo.
pause
