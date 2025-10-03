@echo off
echo تشغيل نظام نقاط البيع...
cd /d "%~dp0"
.\.venv\Scripts\python.exe -m src.main
pause
