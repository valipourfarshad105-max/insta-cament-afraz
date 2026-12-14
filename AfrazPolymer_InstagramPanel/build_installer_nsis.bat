@echo off
setlocal EnableExtensions

cd /d "%~dp0"

echo ==========================================
echo   Build Installer (NSIS)
echo ==========================================
echo.

if not exist "dist\AfrazPolymer_InstagramPanel\AfrazPolymer_InstagramPanel.exe" (
    echo [ERROR] EXE build not found.
    echo Please run build_exe.bat first.
    echo.
    pause
    exit /b 1
)

set "MAKENSIS="

if exist "C:\Program Files (x86)\NSIS\makensis.exe" (
    set "MAKENSIS=C:\Program Files (x86)\NSIS\makensis.exe"
)
if exist "C:\Program Files\NSIS\makensis.exe" (
    set "MAKENSIS=C:\Program Files\NSIS\makensis.exe"
)

if not defined MAKENSIS (
    where makensis >nul 2>nul
    if %errorlevel%==0 (
        set "MAKENSIS=makensis"
    )
)

if not defined MAKENSIS (
    echo [ERROR] NSIS (makensis.exe) was not found.
    echo Please install NSIS 3 from:
    echo https://nsis.sourceforge.io/Download
    echo.
    pause
    exit /b 1
)

if not exist "installer_output" mkdir "installer_output"

echo [INFO] Using makensis: %MAKENSIS%
"%MAKENSIS%" installer_nsis.nsi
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
