@echo off
cd "%~dp0"
set "scriptPath=src/Zools/ZOOLS_VBS_1_Disable.ps1"  

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%scriptPath%"

exit /b %errorlevel%