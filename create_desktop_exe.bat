@echo off
echo 🔧 إنشاء ملف EXE مع أيقونة المفتاح الميكانيكي...
echo.

echo [1/4] تثبيت المكتبات المطلوبة...
.\.venv\Scripts\pip.exe install pyinstaller pillow --quiet

echo [2/4] إنشاء أيقونة المفتاح الميكانيكي...
.\.venv\Scripts\python.exe create_icon.py

echo [3/4] بناء ملف EXE...
.\.venv\Scripts\pyinstaller.exe --onefile --windowed --name="نظام نقاط البيع" --icon=assets/icons/mechanical_key.ico --add-data="assets;assets" --hidden-import=pymongo --hidden-import=openpyxl --hidden-import=PyQt5 --hidden-import=PyQt5.QtCore --hidden-import=PyQt5.QtWidgets --hidden-import=PyQt5.QtGui src/main.py

echo [4/4] نسخ الملف إلى سطح المكتب...
copy "dist\نظام نقاط البيع.exe" "%USERPROFILE%\Desktop\نظام نقاط البيع.exe" >nul

echo.
echo ✅ تم بنجاح!
echo 📁 الملف موجود على سطح المكتب: "نظام نقاط البيع.exe"
echo 🔑 مع أيقونة المفتاح الميكانيكي
echo.
pause
