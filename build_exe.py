#!/usr/bin/env python3
"""
سكريبت لإنشاء ملف EXE من البرنامج
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_pyinstaller():
    """التحقق من وجود PyInstaller وتثبيته إذا لم يكن موجوداً"""
    try:
        import PyInstaller
        print("✅ PyInstaller موجود")
        return True
    except ImportError:
        print("📦 PyInstaller غير موجود. جاري التثبيت...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
            print("✅ تم تثبيت PyInstaller بنجاح")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ فشل في تثبيت PyInstaller: {e}")
            return False

def create_spec_file():
    """إنشاء ملف spec مخصص للبرنامج"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

import os
from pathlib import Path

block_cipher = None

# مسار المشروع
project_path = Path(__file__).parent

a = Analysis(
    ['src/main.py'],
    pathex=[str(project_path)],
    binaries=[],
    datas=[
        ('src', 'src'),
        ('*.md', '.'),
        ('*.txt', '.'),
        ('*.sql', '.'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtWidgets', 
        'PySide6.QtGui',
        'sqlite3',
        'datetime',
        'json',
        'os',
        'sys',
        'pathlib',
        'typing',
        'openpyxl',
        'reportlab',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='نظام_إدارة_قطع_الغيار',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
    version_info=None,
)
'''
    
    with open('pos_system.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ تم إنشاء ملف pos_system.spec")

def build_exe():
    """بناء ملف EXE"""
    print("🔨 بدء عملية بناء ملف EXE...")
    
    try:
        # تشغيل PyInstaller
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--onefile",
            "--windowed", 
            "--name", "نظام_إدارة_قطع_الغيار",
            "--add-data", "src;src",
            "--hidden-import", "PySide6.QtCore",
            "--hidden-import", "PySide6.QtWidgets",
            "--hidden-import", "PySide6.QtGui",
            "--hidden-import", "sqlite3",
            "--hidden-import", "openpyxl",
            "--hidden-import", "reportlab",
            "main_standalone.py"
        ]
        
        print("🔄 جاري تشغيل PyInstaller...")
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("✅ تم بناء ملف EXE بنجاح!")
            
            # البحث عن ملف EXE
            dist_folder = Path("dist")
            if dist_folder.exists():
                exe_files = list(dist_folder.glob("*.exe"))
                if exe_files:
                    exe_file = exe_files[0]
                    print(f"📁 ملف EXE موجود في: {exe_file.absolute()}")
                    
                    # نسخ قاعدة البيانات إذا كانت موجودة
                    db_file = Path("pos_data.sqlite3")
                    if db_file.exists():
                        shutil.copy2(db_file, dist_folder / "pos_data.sqlite3")
                        print("📋 تم نسخ قاعدة البيانات إلى مجلد التوزيع")
                    
                    return True
                else:
                    print("❌ لم يتم العثور على ملف EXE في مجلد dist")
            else:
                print("❌ مجلد dist غير موجود")
                
        else:
            print("❌ فشل في بناء ملف EXE:")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            
        return False
        
    except Exception as e:
        print(f"❌ خطأ في بناء ملف EXE: {e}")
        return False

def create_simple_exe():
    """إنشاء EXE بطريقة مبسطة"""
    print("🔨 محاولة إنشاء EXE بطريقة مبسطة...")
    
    try:
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--onefile",
            "--noconsole",
            "--add-data", "src;src",
            "main_standalone.py"
        ]
        
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ تم إنشاء EXE بطريقة مبسطة!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ فشل في الطريقة المبسطة: {e}")
        return False

def cleanup():
    """تنظيف الملفات المؤقتة"""
    print("🧹 تنظيف الملفات المؤقتة...")
    
    folders_to_remove = ["build", "__pycache__"]
    files_to_remove = ["*.spec"]
    
    for folder in folders_to_remove:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"🗑️ تم حذف مجلد: {folder}")
    
    import glob
    for pattern in files_to_remove:
        for file in glob.glob(pattern):
            os.remove(file)
            print(f"🗑️ تم حذف ملف: {file}")

def main():
    print("=" * 60)
    print("🏗️  إنشاء ملف EXE لنظام إدارة قطع الغيار")
    print("=" * 60)
    
    # التحقق من PyInstaller
    if not check_pyinstaller():
        print("❌ لا يمكن المتابعة بدون PyInstaller")
        return
    
    # محاولة بناء EXE
    success = build_exe()
    
    if not success:
        print("\n🔄 محاولة الطريقة المبسطة...")
        success = create_simple_exe()
    
    if success:
        print("\n🎉 تم إنشاء ملف EXE بنجاح!")
        print("📁 ابحث عن الملف في مجلد 'dist'")
        
        # عرض تعليمات الاستخدام
        print("\n📋 تعليمات الاستخدام:")
        print("1. انسخ ملف EXE إلى أي مكان تريده")
        print("2. انسخ ملف pos_data.sqlite3 (إذا كان موجوداً) إلى نفس مجلد EXE")
        print("3. شغل ملف EXE مباشرة")
        
    else:
        print("\n❌ فشل في إنشاء ملف EXE")
        print("💡 تأكد من:")
        print("   - تثبيت جميع المكتبات المطلوبة")
        print("   - عدم وجود أخطاء في الكود")
        print("   - صلاحيات الكتابة في المجلد")
    
    # تنظيف الملفات المؤقتة
    cleanup()

if __name__ == "__main__":
    main()
