@echo off
setlocal enabledelayedexpansion

:: ==========================================================================
:: IMPORTANT: Please update this path to your 32-bit python.exe
:: Common locations for 32-bit Python:
:: "C:\Python311-32\python.exe"
:: "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311-32\python.exe"
:: "C:\Program Files (x86)\Python311\python.exe"
set PYTHON_32BIT_PATH="C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311-32\python.exe"
:: ==========================================================================

echo.
echo ===============================================================
echo      Building 32-bit Version
echo ===============================================================
echo.

:: Check for 32-bit Python - try multiple common locations
set FOUND_PYTHON=0

if exist %PYTHON_32BIT_PATH% (
    set FOUND_PYTHON=1
    echo [INFO] Found 32-bit Python at: %PYTHON_32BIT_PATH%
) else (
    echo [INFO] Trying alternative Python 32-bit locations...
    
    :: Try Python 3.11 32-bit in Program Files (x86)
    if exist "C:\Program Files (x86)\Python311\python.exe" (
        set PYTHON_32BIT_PATH="C:\Program Files (x86)\Python311\python.exe"
        set FOUND_PYTHON=1
        echo [INFO] Found 32-bit Python at: !PYTHON_32BIT_PATH!
    )
    
    :: Try Python 3.10 32-bit
    if !FOUND_PYTHON! == 0 if exist "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310-32\python.exe" (
        set PYTHON_32BIT_PATH="C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310-32\python.exe"
        set FOUND_PYTHON=1
        echo [INFO] Found 32-bit Python at: !PYTHON_32BIT_PATH!
    )
    
    :: Try system Python 3.11
    if !FOUND_PYTHON! == 0 if exist "C:\Python311-32\python.exe" (
        set PYTHON_32BIT_PATH="C:\Python311-32\python.exe"
        set FOUND_PYTHON=1
        echo [INFO] Found 32-bit Python at: !PYTHON_32BIT_PATH!
    )
)

if %FOUND_PYTHON% == 0 (
    echo [ERROR] 32-bit Python not found in any common location.
    echo         Please install Python 3.11 32-bit or edit build_32bit.bat
    echo         and set the correct PYTHON_32BIT_PATH variable.
    echo.
    echo         Download from: https://www.python.org/downloads/windows/
    echo         Make sure to select the 32-bit version!
    goto :eof
)

echo.

:: Clean up old venv if it exists
if exist ".venv32\" (
    echo [INFO] Removing old 32-bit venv...
    rmdir /s /q .venv32
)

:: Set directory names
set VENV_DIR=.venv32
set DIST_DIR=dist_32bit

:: Create 32-bit virtual environment
if not exist "%VENV_DIR%\" (
    echo [INFO] Creating 32-bit venv in '%VENV_DIR%'...
    %PYTHON_32BIT_PATH% -m venv %VENV_DIR%
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create the virtual environment.
        goto :eof
    )
    echo [SUCCESS] Virtual environment created.
) else (
    echo [INFO] Using existing 32-bit venv in '%VENV_DIR%'.
)
echo.

:: Activate and install requirements
echo [INFO] Installing required packages...
call "%VENV_DIR%\Scripts\activate.bat"

echo [INFO] Upgrading pip...
python.exe -m pip install --upgrade pip

echo [INFO] Installing PySide6...
pip install PySide6

echo [INFO] Installing other requirements...
pip install openpyxl reportlab pyinstaller bcrypt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install packages from requirements.txt.
    goto :eof
)
echo [SUCCESS] Packages installed.
echo.

:: Build the 32-bit EXE
echo [INFO] Building the 32-bit EXE...
echo        (This may take a few minutes)
pyinstaller.exe --onefile ^
    --windowed ^
    --name="SparePartsPOS_32bit" ^
    --icon="assets\icons\mechanical_key.ico" ^
    --add-data="src;src" ^
    --add-data="database_schema.sql;." ^
    --hidden-import="PySide6" ^
    --hidden-import="PySide6.QtCore" ^
    --hidden-import="PySide6.QtGui" ^
    --hidden-import="PySide6.QtWidgets" ^
    --collect-all="PySide6" ^
    --distpath="%DIST_DIR%" ^
    --workpath="build_32bit" ^
    --specpath="." ^
    run_app.py

if %errorlevel% neq 0 (
    echo [ERROR] Failed to build the 32-bit EXE.
    goto :eof
)

echo.
echo ===============================================================
echo [SUCCESS] 32-bit version built successfully!
echo ===============================================================
echo.
echo [INFO] The EXE file is in the '%DIST_DIR%' folder.
echo.
echo [IMPORTANT] Next Steps:
echo    1. Go to the '%DIST_DIR%' folder.
echo    2. Copy 'pos_data.sqlite3' from the main project folder.
echo    3. Paste it into the '%DIST_DIR%' folder next to the new EXE.
echo.

:eof
endlocal
pause
