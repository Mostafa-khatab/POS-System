# PowerShell script to build 32-bit compatible executable
Write-Host "===============================================================" -ForegroundColor Green
Write-Host "     Building POS System Executable" -ForegroundColor Green  
Write-Host "===============================================================" -ForegroundColor Green

# Check Python version
Write-Host "[INFO] Checking Python installation..." -ForegroundColor Yellow
python --version
python -c "import platform; print('Architecture:', platform.architecture()[0])"

# Install PyQt5 (better 32-bit compatibility than PySide6)
Write-Host "[INFO] Installing PyQt5 (better compatibility)..." -ForegroundColor Yellow
python -m pip install PyQt5

# Install other requirements
Write-Host "[INFO] Installing other requirements..." -ForegroundColor Yellow
python -m pip install openpyxl reportlab pyinstaller bcrypt

# Create PyQt5 version of main.py
Write-Host "[INFO] Creating PyQt5 version..." -ForegroundColor Yellow
$mainContent = Get-Content "src\main.py" -Raw -Encoding UTF8
$mainContent = $mainContent -replace "from PySide6\.QtWidgets import", "from PyQt5.QtWidgets import"
$mainContent = $mainContent -replace "from PySide6\.QtCore import", "from PyQt5.QtCore import" 
$mainContent = $mainContent -replace "from PySide6\.QtGui import", "from PyQt5.QtGui import"
$mainContent | Out-File "src\main_pyqt5.py" -Encoding UTF8

# Create PyQt5 version of ui.py if it exists
if (Test-Path "src\ui.py") {
    Write-Host "[INFO] Converting UI file to PyQt5..." -ForegroundColor Yellow
    $uiContent = Get-Content "src\ui.py" -Raw -Encoding UTF8
    $uiContent = $uiContent -replace "from PySide6\.QtWidgets import", "from PyQt5.QtWidgets import"
    $uiContent = $uiContent -replace "from PySide6\.QtCore import", "from PyQt5.QtCore import"
    $uiContent = $uiContent -replace "from PySide6\.QtGui import", "from PyQt5.QtGui import"
    $uiContent | Out-File "src\ui_pyqt5.py" -Encoding UTF8
}

# Create run file for PyQt5
Write-Host "[INFO] Creating PyQt5 run file..." -ForegroundColor Yellow
@"
from src.main_pyqt5 import main

if __name__ == "__main__":
    main()
"@ | Out-File "run_app_pyqt5.py" -Encoding UTF8

# Build executable
Write-Host "[INFO] Building executable (this may take several minutes)..." -ForegroundColor Yellow
pyinstaller --onefile --windowed --name="SparePartsPOS_Final" --icon="assets\icons\mechanical_key.ico" --add-data="src;src" --add-data="database_schema.sql;." run_app_pyqt5.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "===============================================================" -ForegroundColor Green
    Write-Host "[SUCCESS] Executable built successfully!" -ForegroundColor Green
    Write-Host "===============================================================" -ForegroundColor Green
    Write-Host "[INFO] The EXE file is in the 'dist' folder." -ForegroundColor Yellow
    Write-Host "[IMPORTANT] Copy 'pos_data.sqlite3' to the 'dist' folder next to the EXE." -ForegroundColor Red
} else {
    Write-Host "[ERROR] Build failed. Check the error messages above." -ForegroundColor Red
}

Write-Host "Press any key to continue..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
