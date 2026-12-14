@echo off
setlocal EnableExtensions

cd /d "%~dp0"

echo ==========================================
echo   Build Installer (Inno Setup)
echo ==========================================
echo.

if not exist "dist\AfrazPolymer_InstagramPanel\AfrazPolymer_InstagramPanel.exe" (
    echo [ERROR] EXE build not found.
    echo Please run build_exe.bat first.
    echo.
    pause
    exit /b 1
)

set "ISCC="

if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
)
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
)

if not defined ISCC (
    where ISCC >nul 2>nul
    if %errorlevel%==0 (
        set "ISCC=ISCC"
    )
)

if not defined ISCC (
    echo [ERROR] Inno Setup 6 (ISCC.exe) was not found.
    echo Please install Inno Setup 6 from:
    echo https://jrsoftware.org/isdl.php
    echo.
    pause
    exit /b 1
)

echo [INFO] Using ISCC: %ISCC%
"%ISCC%" "installer.iss"
if errorlevel 1 (
    echo.
    echo [ERROR] Installer build failed.
    pause
    exit /b 1
)

echo.
echo [OK] Installer created:
echo installer_output\AfrazPolymer_InstagramPanel_Setup.exe
echo.
pause
