@echo off
echo Quick Setup for Face Sheet System
echo ==================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python from: https://www.python.org/
    pause
    exit
)

echo Python found. Installing required packages...
pip install flask flask-sqlalchemy reportlab --quiet

echo Testing installation...
python -c "import flask, flask_sqlalchemy, reportlab" 2>nul
if errorlevel 1 (
    echo Package installation failed
    pause
    exit
)

echo Setup complete!
echo.
echo Starting server...
python app.py