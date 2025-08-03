@echo off
chcp 65001 >nul
cls
echo Facesheet Management System
echo ===========================

echo Checking libraries...
python -c "import flask" 2>nul
if errorlevel 1 (
    echo ERROR: Flask not installed
    echo Please run: install_libs.cmd
    pause
    exit /b 1
)

python -c "import reportlab" 2>nul
if errorlevel 1 (
    echo ERROR: ReportLab not installed  
    echo Please run: install_libs.cmd
    pause
    exit /b 1
)

echo Libraries OK
echo.
echo Starting server...
echo Server will start on: http://localhost:5000
echo Press Ctrl+C to stop
echo.

set FLASK_ENV=development
set FLASK_DEBUG=1

python app.py

pause