@echo off
cd /d "%~dp0"

echo Checking GitHub for most recent version...
echo.

git pull
if errorlevel 1 (
    echo git pull failed. Exitting.
    pause
    exit /b 1
)

echo.
echo Running Zools Updater...

cd src
python main.py

pause