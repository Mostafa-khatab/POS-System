@echo off
echo [INFO] Activating 32-bit PyQt5 environment...
call .venv32_pyqt5\Scripts\activate.bat

echo [INFO] Verifying PyQt5 installation...
python -c "import PyQt5; print('PyQt5 is available')"
if %errorlevel% neq 0 (
    echo [ERROR] PyQt5 not found in environment
    pause
    exit /b 1
)

echo [INFO] Ensuring PDF dependencies are installed (fpdf)...
python -m pip install --disable-pip-version-check -q fpdf

echo [INFO] Cleaning old build...
rem Try to stop any running instance to unlock the file
taskkill /F /IM SparePartsPOS_32bit_PyQt5.exe >nul 2>&1
rem small wait to let OS release file handles
ping -n 2 127.0.0.1 >nul
rem Remove read-only if set and delete the old EXE (retry up to 3 times)
if exist "dist_32bit_pyqt5\SparePartsPOS_32bit_PyQt5.exe" (
  attrib -R "dist_32bit_pyqt5\SparePartsPOS_32bit_PyQt5.exe" >nul 2>&1
  del /F /Q "dist_32bit_pyqt5\SparePartsPOS_32bit_PyQt5.exe" >nul 2>&1
  if exist "dist_32bit_pyqt5\SparePartsPOS_32bit_PyQt5.exe" (
    ping -n 2 127.0.0.1 >nul
    del /F /Q "dist_32bit_pyqt5\SparePartsPOS_32bit_PyQt5.exe" >nul 2>&1
  )
)

echo [INFO] Building 32-bit executable with PyQt5...
pyinstaller --noconfirm --onefile --windowed --name=SparePartsPOS_32bit_PyQt5 --icon=assets\icons\mechanical_key.ico --add-data=src;src --add-data=database_schema.sql;. --add-data=fonts;fonts --hidden-import=fpdf --distpath=dist_32bit_pyqt5 --workpath=build_32bit_pyqt5 --specpath=. run_app_pyqt5.py

if %errorlevel% neq 0 (
    echo [ERROR] Build failed
    pause
    exit /b 1
)

echo [INFO] Copying database...
copy pos_data.sqlite3 dist_32bit_pyqt5\

echo [SUCCESS] 32-bit executable built successfully!
echo [INFO] Files are in: dist_32bit_pyqt5\
echo [INFO] - SparePartsPOS_32bit_PyQt5.exe
echo [INFO] - pos_data.sqlite3

pause
