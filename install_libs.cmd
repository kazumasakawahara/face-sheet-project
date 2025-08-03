@echo off
chcp 65001 >nul
cls
echo Python Environment Setup
echo ========================

echo [1] Python Check...
python --version
if errorlevel 1 (
    echo ERROR: Python not found
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [2] pip Check...
python -m pip --version
if errorlevel 1 (
    echo ERROR: pip not found
    pause
    exit /b 1
)

echo [3] Installing packages...
echo Installing Flask...
python -m pip install flask
echo Installing Flask-SQLAlchemy...
python -m pip install flask-sqlalchemy
echo Installing ReportLab...
python -m pip install reportlab

echo [4] Verification...
python -c "import flask; print('Flask OK')"
python -c "import flask_sqlalchemy; print('SQLAlchemy OK')"
python -c "import reportlab; print('ReportLab OK')"

echo.
echo SUCCESS: All packages installed!
echo You can now run: start_app.cmd
echo.
pause