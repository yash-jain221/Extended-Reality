@echo off
REM Convert dataset to NeRF Synthetic (Lego) format
REM Run this after COLMAP processing completes

setlocal enabledelayedexpansion

echo.
echo ===========================================================
echo Converting to NeRF Synthetic (Lego) Format
echo ===========================================================
echo.

REM Check if transforms.json exists
if not exist "transforms.json" (
    echo ERROR: transforms.json not found!
    echo Make sure you've run COLMAP processing first:
    echo   ns-process-data colmap --data raw --output-dir .
    pause
    exit /b 1
)

echo Running conversion script...
python convert_to_lego_format.py --dataset-dir .

if errorlevel 1 (
    echo.
    echo Conversion failed! Check output above for errors.
    pause
    exit /b 1
)

echo.
echo ===========================================================
echo Conversion Complete!
echo ===========================================================
echo.
echo You can now train with nerfacto or instant-ngp:
echo   ns-train nerfacto --data . --relative-model-dir outputs
echo.

pause
