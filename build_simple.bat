@echo off
setlocal

echo.
echo ===============================================================
echo      Building Windows Executable (Compatible Version)
echo ===============================================================
echo.

:: Use current Python installation
echo [INFO] Using current Python installation...
python --version
echo.

:: Clean up old build directories
if exist "dist_simple\" (
    echo [INFO] Removing old dist_simple folder...
    rmdir /s /q dist_simple
)

if exist "build_simple\" (
    echo [INFO] Removing old build_simple folder...
    rmdir /s /q build_simple
)

:: Install/upgrade required packages
echo [INFO] Installing/upgrading required packages...
python -m pip install --upgrade pip
python -m pip install --upgrade pyinstaller

:: Check what GUI library is available
echo [INFO] Checking available GUI libraries...
python -c "import sys; print('Python path:', sys.executable)"

:: Build the EXE
echo [INFO] Building the executable...
echo        (This may take a few minutes)

:: Use a simpler PyInstaller command that should work with your current setup
pyinstaller --onefile --windowed --name="SparePartsPOS" --icon="assets\icons\mechanical_key.ico" --add-data="src;src" --add-data="database_schema.sql;." --distpath="dist_simple" --workpath="build_simple" --specpath="." run_app.py

if %errorlevel% neq 0 (
    echo [ERROR] Failed to build the executable.
    echo [INFO] Trying alternative build method...
    
    :: Try without icon if that was the issue
    pyinstaller --onefile --windowed --name="SparePartsPOS" --add-data="src;src" --add-data="database_schema.sql;." --distpath="dist_simple" --workpath="build_simple" --specpath="." run_app.py
    
    if %errorlevel% neq 0 (
        echo [ERROR] Alternative build method also failed.
        goto :eof
    )
)

echo.
echo ===============================================================
echo [SUCCESS] Executable built successfully!
echo ===============================================================
echo.
echo [INFO] The EXE file is in the 'dist_simple' folder.
echo.
echo [IMPORTANT] Next Steps:
echo    1. Go to the 'dist_simple' folder.
echo    2. Copy 'pos_data.sqlite3' from the main project folder.
echo    3. Paste it into the 'dist_simple' folder next to the new EXE.
echo.
echo [NOTE] This executable should work on most Windows systems.
echo        Test it on your development machine first before deploying.
echo.

:eof
endlocal
pause
