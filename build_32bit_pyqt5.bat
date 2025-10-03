@echo off
setlocal enabledelayedexpansion

:: ==========================================================================
:: Building 32-bit version using PyQt5 (better 32-bit support)
:: ==========================================================================

echo.
echo ===============================================================
echo      Building 32-bit Version with PyQt5
echo ===============================================================
echo.

:: Check for 32-bit Python - try multiple common locations
set FOUND_PYTHON=0
set PYTHON_32BIT_PATH="C:\Python39-32\python.exe"

if exist %PYTHON_32BIT_PATH% (
    set FOUND_PYTHON=1
    echo [INFO] Found 32-bit Python at: %PYTHON_32BIT_PATH%
) else (
    echo [INFO] Trying alternative Python 32-bit locations...
    
    :: Try Python 3.9 32-bit in AppData
    if exist "C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python39-32\python.exe" (
        set PYTHON_32BIT_PATH="C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python39-32\python.exe"
        set FOUND_PYTHON=1
        echo [INFO] Found 32-bit Python at: !PYTHON_32BIT_PATH!
    )
    
    :: Try Python 3.11 32-bit in Program Files (x86)
    if !FOUND_PYTHON! == 0 if exist "C:\Program Files (x86)\Python311\python.exe" (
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
    echo         Please install Python 3.11 32-bit or edit this script
    echo         and set the correct PYTHON_32BIT_PATH variable.
    echo.
    echo         Download from: https://www.python.org/downloads/windows/
    echo         Make sure to select the 32-bit version!
    goto :eof
)

echo.

:: Clean up old venv if it exists
if exist ".venv32_pyqt5\" (
    echo [INFO] Removing old 32-bit PyQt5 venv...
    rmdir /s /q .venv32_pyqt5
)

:: Set directory names
set VENV_DIR=.venv32_pyqt5
set DIST_DIR=dist_32bit_pyqt5

:: Create 32-bit virtual environment
if not exist "%VENV_DIR%\" (
    echo [INFO] Creating 32-bit PyQt5 venv in '%VENV_DIR%'...
    %PYTHON_32BIT_PATH% -m venv %VENV_DIR%
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create the virtual environment.
        goto :eof
    )
    echo [SUCCESS] Virtual environment created.
) else (
    echo [INFO] Using existing 32-bit PyQt5 venv in '%VENV_DIR%'.
)
echo.

:: Activate and install requirements
echo [INFO] Installing required packages...
call "%VENV_DIR%\Scripts\activate.bat"

echo [INFO] Upgrading pip...
python.exe -m pip install --upgrade pip

echo [INFO] Installing PyQt5 (32-bit compatible)...
pip install PyQt5

echo [INFO] Installing other requirements...
pip install openpyxl reportlab pyinstaller bcrypt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install packages.
    goto :eof
)
echo [SUCCESS] Packages installed.
echo.

:: Create PyQt5 version of the main file
echo [INFO] Creating PyQt5 version of the application...
if not exist "src\main_pyqt5.py" (
    echo [INFO] Converting PySide6 code to PyQt5...
    python -c "
import os
import re

# Read the original main.py
with open('src/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace PySide6 imports with PyQt5
content = re.sub(r'from PySide6\.QtWidgets import', 'from PyQt5.QtWidgets import', content)
content = re.sub(r'from PySide6\.QtCore import', 'from PyQt5.QtCore import', content)
content = re.sub(r'from PySide6\.QtGui import', 'from PyQt5.QtGui import', content)
content = re.sub(r'PySide6\.QtWidgets', 'PyQt5.QtWidgets', content)
content = re.sub(r'PySide6\.QtCore', 'PyQt5.QtCore', content)
content = re.sub(r'PySide6\.QtGui', 'PyQt5.QtGui', content)

# Write PyQt5 version
with open('src/main_pyqt5.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('PyQt5 version created successfully!')
"
)

:: Create PyQt5 version of UI file if it exists
if exist "src\ui.py" (
    echo [INFO] Converting UI file to PyQt5...
    python -c "
import os
import re

# Read the original ui.py
with open('src/ui.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace PySide6 imports with PyQt5
content = re.sub(r'from PySide6\.QtWidgets import', 'from PyQt5.QtWidgets import', content)
content = re.sub(r'from PySide6\.QtCore import', 'from PyQt5.QtCore import', content)
content = re.sub(r'from PySide6\.QtGui import', 'from PyQt5.QtGui import', content)
content = re.sub(r'PySide6\.QtWidgets', 'PyQt5.QtWidgets', content)
content = re.sub(r'PySide6\.QtCore', 'PyQt5.QtCore', content)
content = re.sub(r'PySide6\.QtGui', 'PyQt5.QtGui', content)

# Write PyQt5 version
with open('src/ui_pyqt5.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('PyQt5 UI version created successfully!')
"
)

:: Create a run file for PyQt5 version
echo [INFO] Creating PyQt5 run file...
echo from src.main_pyqt5 import main > run_app_pyqt5.py
echo. >> run_app_pyqt5.py
echo if __name__ == "__main__": >> run_app_pyqt5.py
echo     main() >> run_app_pyqt5.py

:: Build the 32-bit EXE with PyQt5
echo [INFO] Building the 32-bit PyQt5 EXE...
echo        (This may take a few minutes)
pyinstaller.exe --onefile ^
    --windowed ^
    --name="SparePartsPOS_32bit_PyQt5" ^
    --icon="assets\icons\mechanical_key.ico" ^
    --add-data="src;src" ^
    --add-data="database_schema.sql;." ^
    --hidden-import="PyQt5" ^
    --hidden-import="PyQt5.QtCore" ^
    --hidden-import="PyQt5.QtGui" ^
    --hidden-import="PyQt5.QtWidgets" ^
    --collect-all="PyQt5" ^
    --distpath="%DIST_DIR%" ^
    --workpath="build_32bit_pyqt5" ^
    --specpath="." ^
    run_app_pyqt5.py

if %errorlevel% neq 0 (
    echo [ERROR] Failed to build the 32-bit PyQt5 EXE.
    goto :eof
)

echo.
echo ===============================================================
echo [SUCCESS] 32-bit PyQt5 version built successfully!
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
