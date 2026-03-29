@echo off
echo ===================================================
echo Standalone Android Emulator - Uninstaller
echo ===================================================
echo.
echo WARNING: This will permanently DELETE all downloaded 
echo Android system images, your virtual devices (AVDs),
echo and any saved data inside the emulator.
echo.
set /p confirm="Are you sure you want to proceed? (Y/N): "
if /I "%confirm%" NEQ "Y" goto cancel

echo.
echo Closing any running emulator processes...
taskkill /F /IM qemu-system-x86_64.exe >nul 2>&1
taskkill /F /IM emulator.exe >nul 2>&1
taskkill /F /IM adb.exe >nul 2>&1

echo.
echo Removing Android SDK Directory (C:\StandaloneAndroidSDK)...
rd /s /q "C:\StandaloneAndroidSDK" 2>nul
rd /s /q "C:\Users\%USERNAME%\Downloads\apps\emulator\StandaloneAndroidSDK" 2>nul

echo Removing hidden Android Configurations (C:\Users\%USERNAME%\.android)...
rd /s /q "C:\Users\%USERNAME%\.android" 2>nul

echo.
echo Uninstallation Complete! You can now delete this folder/shortcut.
pause
exit

:cancel
echo.
echo Uninstallation cancelled.
pause
