@echo off
chcp 65001 > nul
echo ================================================================
echo 🏗️  إنشاء ملف EXE لنظام إدارة قطع الغيار
echo ================================================================
echo.

echo 📦 تفعيل البيئة الافتراضية...
call .venv\Scripts\activate

echo 🔨 بدء عملية إنشاء EXE...
python build_exe.py

echo.
echo ✅ انتهت العملية!
echo 📁 ابحث عن ملف EXE في مجلد 'dist'
echo.
pause
