@echo off
REM Create Flask Backend Structure
setlocal enabledelayedexpansion

set "BASE_PATH=C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend"

REM Create all directories
for %%D in ("%BASE_PATH%" "%BASE_PATH%\models" "%BASE_PATH%\utils" "%BASE_PATH%\routes" "%BASE_PATH%\middleware") do (
    if not exist "%%D" mkdir "%%D"
    echo Created: %%D
)

echo.
echo ✓ All directories created successfully!
echo Backend path: %BASE_PATH%
pause
