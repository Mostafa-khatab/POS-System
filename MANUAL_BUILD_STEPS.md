# خطوات يدوية لإنشاء ملف EXE يعمل على 32 بت

## الطريقة السريعة (باستخدام Python الحالي)

### الخطوة 1: تثبيت المكتبات المطلوبة
افتح PowerShell في مجلد المشروع وقم بتشغيل:

```powershell
# تثبيت PyQt5 بدلاً من PySide6
python -m pip install PyQt5

# تثبيت باقي المكتبات
python -m pip install openpyxl reportlab pyinstaller bcrypt
```

### الخطوة 2: إنشاء نسخة PyQt5 من الملفات

قم بإنشاء ملف `src/main_pyqt5.py` بنسخ محتوى `src/main.py` وتغيير:
- `from PySide6.QtWidgets import` → `from PyQt5.QtWidgets import`
- `from PySide6.QtCore import` → `from PyQt5.QtCore import`
- `from PySide6.QtGui import` → `from PyQt5.QtGui import`

### الخطوة 3: إنشاء نسخة PyQt5 من UI
قم بإنشاء ملف `src/ui_pyqt5.py` بنسخ محتوى `src/ui.py` وتغيير نفس الاستيرادات.

### الخطوة 4: إنشاء ملف تشغيل PyQt5
قم بإنشاء ملف `run_app_pyqt5.py`:
```python
from src.main_pyqt5 import main

if __name__ == "__main__":
    main()
```

### الخطوة 5: بناء الملف التنفيذي
```powershell
pyinstaller --onefile --windowed --name="SparePartsPOS_PyQt5" --icon="assets\icons\mechanical_key.ico" --add-data="src;src" --add-data="database_schema.sql;." run_app_pyqt5.py
```

### الخطوة 6: نسخ قاعدة البيانات
```powershell
copy pos_data.sqlite3 dist\
```

## إذا لم تعمل الطريقة الأولى

### البديل: استخدام الملف التنفيذي الموجود
الملف `SparePartsPOS_32bit.exe` الموجود في مجلد `dist_32bit` قد يعمل على نظام العميل حتى لو لم يعمل على جهازك.

**اختبر هذا:**
1. انسخ `SparePartsPOS_32bit.exe` من مجلد `dist_32bit`
2. انسخ `pos_data.sqlite3` 
3. ضعهما في مجلد واحد
4. جرب تشغيل الملف التنفيذي

## الحل الأكيد: تثبيت Python 3.9 32-bit

إذا لم تعمل الطرق السابقة:

1. **حمل Python 3.9.13 32-bit** من:
   https://www.python.org/downloads/release/python-3913/
   
2. **ثبته في مجلد منفصل** مثل `C:\Python39-32\`

3. **استخدم هذا الأمر للبناء:**
```cmd
C:\Python39-32\python.exe -m pip install PyQt5 openpyxl reportlab pyinstaller bcrypt
C:\Python39-32\Scripts\pyinstaller.exe --onefile --windowed --name="SparePartsPOS_32bit_Final" --add-data="src;src" --add-data="database_schema.sql;." run_app.py
```

## اختبار الملف التنفيذي

قبل إرساله للعميل:
1. انسخ الملف التنفيذي إلى مجلد جديد
2. انسخ `pos_data.sqlite3` معه
3. شغل الملف التنفيذي للتأكد من عمله
4. إذا عمل، فسيعمل عند العميل أيضاً

## ملاحظات مهمة

- الملف التنفيذي المبني بـ Python 64-bit قد يعمل على أنظمة 32-bit إذا كانت المكتبات متوافقة
- PyQt5 أفضل من PySide6 للأنظمة القديمة
- تأكد من وجود ملف قاعدة البيانات مع الملف التنفيذي دائماً
