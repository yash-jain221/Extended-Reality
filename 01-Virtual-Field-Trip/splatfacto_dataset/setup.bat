@echo off
REM Splatfacto Dataset Setup - Windows Batch Script
REM This script sets up and processes the dataset for nerfstudio training

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo Splatfacto Dataset Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

REM Check if nerfstudio is installed
python -c "import nerfstudio" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Warning: nerfstudio not found. Installing...
    echo.
    python -m pip install nerfstudio
    if errorlevel 1 (
        echo.
        echo Error: Failed to install nerfstudio
        pause
        exit /b 1
    )
)

echo nerfstudio detected successfully!
echo.

REM Run the Python setup script
echo Running dataset setup...
echo.
python setup_dataset.py

if errorlevel 1 (
    echo.
    echo Setup encountered an error. Please check the logs above.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Processing with COLMAP should have completed
echo 2. Start training with:
echo    ns-train splatfacto --data . --relative-model-dir outputs
echo.
echo 3. View the results with:
echo    ns-viewer
echo.

pause
