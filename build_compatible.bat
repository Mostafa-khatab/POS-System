@echo off
setlocal enabledelayedexpansion

echo.
echo ===============================================================
echo      Building Compatible Windows Version
echo ===============================================================
echo.

:: Use current Python installation
echo [INFO] Using current Python installation...
python --version
python -c "import platform; print('Architecture:', platform.architecture()[0])"
echo.

:: Clean up old build directories
if exist "dist_compatible\" (
    echo [INFO] Removing old dist_compatible folder...
    rmdir /s /q dist_compatible
)

if exist "build_compatible\" (
    echo [INFO] Removing old build_compatible folder...
    rmdir /s /q build_compatible
)

:: Check if PySide6 is installed
echo [INFO] Checking PySide6 installation...
python -c "import PySide6; print('PySide6 version:', PySide6.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Installing PySide6...
    python -m pip install PySide6
)

:: Verify PySide6 installation
echo [INFO] Verifying PySide6 installation...
python -c "import PySide6; print('PySide6 successfully installed, version:', PySide6.__version__)"
if %errorlevel% neq 0 (
    echo [ERROR] PySide6 installation verification failed.
    goto :eof
)

:: Install other requirements if needed
echo [INFO] Installing/checking other requirements...
python -m pip install openpyxl reportlab pyinstaller bcrypt

:: Build the EXE with compatibility options
echo [INFO] Building the compatible EXE...
echo        (This may take a few minutes)
pyinstaller.exe --onefile ^
    --windowed ^
    --name="SparePartsPOS_Compatible" ^
    --icon="assets\icons\mechanical_key.ico" ^
    --add-data="src;src" ^
    --add-data="database_schema.sql;." ^
    --hidden-import="PySide6" ^
    --hidden-import="PySide6.QtCore" ^
    --hidden-import="PySide6.QtGui" ^
    --hidden-import="PySide6.QtWidgets" ^
    --collect-all="PySide6" ^
    --distpath="dist_compatible" ^
    --workpath="build_compatible" ^
    --specpath="." ^
    run_app.py

if %errorlevel% neq 0 (
    echo [ERROR] Failed to build the EXE.
    goto :eof
)

echo.
echo ===============================================================
echo [SUCCESS] Compatible version built successfully!
echo ===============================================================
echo.
echo [INFO] The EXE file is in the 'dist_compatible' folder.
echo.
echo [IMPORTANT] Next Steps:
echo    1. Go to the 'dist_compatible' folder.
echo    2. Copy 'pos_data.sqlite3' from the main project folder.
echo    3. Paste it into the 'dist_compatible' folder next to the new EXE.
echo.
echo [NOTE] This executable should work on most Windows systems,
echo        including older 32-bit systems with proper runtime libraries.
echo.

:eof
endlocal
pause
