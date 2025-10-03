@echo off
echo Installing required packages...
.\.venv\Scripts\pip.exe install --upgrade pyinstaller pillow pymongo bcrypt openpyxl xlsxwriter pywin32

echo Creating mechanical key icon...
.\.venv\Scripts\python.exe create_icon.py

echo Creating EXE file with icon...
.\.venv\Scripts\pyinstaller.exe ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name=SparePartsPOS ^
  --icon=assets/icons/mechanical_key.ico ^
  --add-data="assets;assets" ^
  --collect-all PySide6 ^
  --hidden-import=pymongo ^
  --hidden-import=bcrypt ^
  --hidden-import=openpyxl ^
  --hidden-import=xlsxwriter ^
  --hidden-import=win32com ^
  --hidden-import=win32com.client ^
  src/main.py

echo Copying EXE to Desktop...
copy "dist\SparePartsPOS.exe" "%USERPROFILE%\Desktop\SparePartsPOS.exe"

echo EXE file created and placed on Desktop!
echo With mechanical key icon
pause
