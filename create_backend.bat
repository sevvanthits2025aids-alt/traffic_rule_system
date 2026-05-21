@echo off
REM Create the backend directory structure
cd C:\Users\Sevvanthi\Desktop\RS_FOLDER

REM Create directories
mkdir backend\models 2>nul
mkdir backend\utils 2>nul
mkdir backend\routes 2>nul
mkdir backend\middleware 2>nul

REM Now run the Python script
python quick_build.py

echo.
echo Flask backend structure has been created!
pause
