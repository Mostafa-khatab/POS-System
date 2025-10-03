# تعليمات إنشاء ملف EXE للويندوز 32 بت

## المتطلبات الأساسية

### 1. تثبيت Python 32-bit
- قم بتحميل Python 3.11 32-bit من الموقع الرسمي: https://www.python.org/downloads/windows/
- **مهم جداً**: تأكد من اختيار النسخة 32-bit وليس 64-bit
- أثناء التثبيت، تأكد من تفعيل خيار "Add Python to PATH"

### 2. التحقق من إصدار Python
افتح Command Prompt وقم بتشغيل:
```cmd
python -c "import platform; print(platform.architecture())"
```
يجب أن يظهر `('32bit', 'WindowsPE')` للتأكد من أن Python 32-bit مثبت بشكل صحيح.

## خطوات إنشاء الملف التنفيذي

### الطريقة الأولى: استخدام السكريبت الجاهز (الأسهل)

1. **افتح مجلد المشروع**
   - انتقل إلى مجلد `POS System`

2. **قم بتشغيل السكريبت**
   - انقر نقراً مزدوجاً على ملف `build_32bit.bat`
   - أو افتح Command Prompt في مجلد المشروع وقم بتشغيل:
   ```cmd
   build_32bit.bat
   ```

3. **انتظر حتى اكتمال العملية**
   - ستستغرق العملية عدة دقائق
   - ستظهر رسائل تفيد بتقدم العملية

4. **العثور على الملف التنفيذي**
   - بعد اكتمال العملية، ستجد الملف في مجلد `dist_32bit`
   - اسم الملف: `SparePartsPOS_32bit.exe`

### الطريقة الثانية: التشغيل اليدوي

إذا لم تعمل الطريقة الأولى، يمكنك تنفيذ الخطوات يدوياً:

1. **إنشاء بيئة افتراضية 32-bit**
   ```cmd
   python -m venv .venv32
   ```

2. **تفعيل البيئة الافتراضية**
   ```cmd
   .venv32\Scripts\activate
   ```

3. **تثبيت المتطلبات**
   ```cmd
   pip install --upgrade pip
   pip install PySide6 openpyxl reportlab pyinstaller bcrypt
   ```

4. **إنشاء الملف التنفيذي**
   ```cmd
   pyinstaller --onefile --windowed --name="SparePartsPOS_32bit" --icon="assets\icons\mechanical_key.ico" --add-data="src;src" --add-data="database_schema.sql;." --distpath="dist_32bit" --workpath="build_32bit" run_app.py
   ```

## خطوات ما بعد الإنشاء

### 1. نسخ قاعدة البيانات
- انسخ ملف `pos_data.sqlite3` من مجلد المشروع الرئيسي
- الصقه في مجلد `dist_32bit` بجانب الملف التنفيذي

### 2. اختبار الملف التنفيذي
- انتقل إلى مجلد `dist_32bit`
- قم بتشغيل `SparePartsPOS_32bit.exe`
- تأكد من أن البرنامج يعمل بشكل صحيح

## حل المشاكل الشائعة

### مشكلة: "Python 32-bit not found"
**الحل:**
1. تأكد من تثبيت Python 32-bit
2. عدّل ملف `build_32bit.bat` وحدث مسار Python في السطر:
   ```
   set PYTHON_32BIT_PATH="مسار_Python_32bit_هنا"
   ```

### مشكلة: "Failed to install packages"
**الحل:**
1. تأكد من اتصال الإنترنت
2. قم بتشغيل Command Prompt كمدير (Run as Administrator)
3. جرب تثبيت الحزم يدوياً:
   ```cmd
   pip install PySide6 openpyxl reportlab pyinstaller bcrypt
   ```

### مشكلة: "Icon file not found"
**الحل:**
- تأكد من وجود ملف `assets\icons\mechanical_key.ico`
- إذا لم يكن موجوداً، احذف الجزء `--icon="assets\icons\mechanical_key.ico"` من الأمر

### مشكلة: الملف التنفيذي لا يعمل على أجهزة أخرى
**الحل:**
- تأكد من أن الجهاز المستهدف يدعم 32-bit
- تأكد من نسخ ملف قاعدة البيانات `pos_data.sqlite3`
- تأكد من أن الجهاز المستهدف لديه Visual C++ Redistributable

## ملاحظات مهمة

1. **حجم الملف**: الملف التنفيذي سيكون كبير الحجم (حوالي 100-200 ميجابايت) لأنه يحتوي على Python وجميع المكتبات المطلوبة.

2. **الأمان**: قد تحذر برامج مكافحة الفيروسات من الملف التنفيذي. هذا أمر طبيعي للملفات المُنشأة بواسطة PyInstaller.

3. **التوافق**: الملف التنفيذي 32-bit سيعمل على أنظمة Windows 32-bit و 64-bit.

4. **التحديثات**: عند تحديث الكود، ستحتاج إلى إعادة إنشاء الملف التنفيذي.

## الدعم

إذا واجهت أي مشاكل:
1. تأكد من اتباع جميع الخطوات بالترتيب
2. تحقق من رسائل الخطأ في Command Prompt
3. تأكد من أن جميع الملفات المطلوبة موجودة في مجلد المشروع
