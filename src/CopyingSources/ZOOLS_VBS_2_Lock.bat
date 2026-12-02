
@echo off
setlocal EnableExtensions
title Disable Virtualization-Based Security

:: ==========================================
:: STEP 1 - Request Administrator privileges
:: ==========================================

net session >nul 2>&1

if %errorlevel% neq 0 (
    echo [INFO] Requesting Administrator privileges...

    powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs"

    exit /b
)

:: ==========================================
:: STEP 2 - Confirmation
:: ==========================================

echo.
echo ==========================================
echo    Disable VBS - Registry Configuration
echo ==========================================
echo.
echo This script will:
echo.
echo   1. Modify the Windows DeviceGuard policy by setting EnableVirtualizationBasedSecurity to 0.
echo   2. Verify the registry modification.
echo   (This ensures VBS doesn't re-enable in the future due to a system update)
echo.
echo   WARNING: Only run this script AFTER disabling VBS in the first place.
echo.

choice /C YN /N /M "Do you want to run this? (Y/N): "

if errorlevel 2 (
    echo.
    echo [INFO] Operation cancelled.
    pause
    exit /b 0
)

:: ==========================================
:: STEP 3 - Modify registry
:: ==========================================

echo.
echo [INFO] Administrator privileges confirmed.
echo.
echo [1/2] Modifying registry...

reg.exe add "HKLM\SOFTWARE\Policies\Microsoft\Windows\DeviceGuard" /v EnableVirtualizationBasedSecurity /t REG_DWORD /d 0 /f

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to modify registry.
    pause
    exit /b 1
)

echo [OK] Registry modification completed.

:: ==========================================
:: STEP 4 - Verify registry
:: ==========================================

echo.
echo [2/2] Verifying registry modification...

reg.exe query "HKLM\SOFTWARE\Policies\Microsoft\Windows\DeviceGuard" /v EnableVirtualizationBasedSecurity

if errorlevel 1 (
    echo.
    echo [ERROR] Registry verification failed.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo    Operation completed successfully!
echo ==========================================
echo.
echo EnableVirtualizationBasedSecurity = 0
echo.
echo A restart may be required for changes to take effect.
echo.

pause
exit /b 0
