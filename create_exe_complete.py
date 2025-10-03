#!/usr/bin/env python3
"""
سكريبت شامل لإنشاء EXE مع تثبيت جميع المتطلبات
"""

import subprocess
import sys
import os
import shutil
from pathlib import Path

def install_requirements():
    """تثبيت جميع المتطلبات"""
    print("📦 تثبيت المتطلبات...")
    
    requirements = [
        "pyinstaller>=5.0.0",
        "PySide6>=6.5.0", 
        "openpyxl>=3.1.0",
        "reportlab>=4.0.0"
    ]
    
    for req in requirements:
        try:
            print(f"   تثبيت {req}...")
            subprocess.run([sys.executable, "-m", "pip", "install", req], 
                         check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print(f"   ⚠️ تم تخطي {req} (قد يكون مثبت بالفعل)")
    
    print("✅ انتهى تثبيت المتطلبات")

def create_exe():
    """إنشاء ملف EXE"""
    print("\n🔨 إنشاء ملف EXE...")
    
    # التأكد من وجود الملف الرئيسي
    if not os.path.exists("main_standalone.py"):
        print("❌ ملف main_standalone.py غير موجود")
        return False
    
    # أمر PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name", "نظام_قطع_الغيار", 
        "--distpath", "dist",
        "--workpath", "build",
        "--specpath", ".",
        "--add-data", "src;src",
        "--hidden-import", "PySide6.QtCore",
        "--hidden-import", "PySide6.QtWidgets", 
        "--hidden-import", "PySide6.QtGui",
        "--hidden-import", "sqlite3",
        "--clean",
        "main_standalone.py"
    ]
    
    try:
        print("🔄 تشغيل PyInstaller...")
        print("   (قد يستغرق عدة دقائق...)")
        
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("✅ تم إنشاء EXE بنجاح!")
            
            # البحث عن الملف
            dist_path = Path("dist")
            exe_files = list(dist_path.glob("*.exe"))
            
            if exe_files:
                exe_file = exe_files[0]
                file_size = exe_file.stat().st_size / (1024*1024)  # MB
                print(f"📁 الملف: {exe_file.name}")
                print(f"📏 الحجم: {file_size:.1f} MB")
                print(f"📍 المسار: {exe_file.absolute()}")
                
                # نسخ قاعدة البيانات إذا وجدت
                db_file = Path("pos_data.sqlite3")
                if db_file.exists():
                    shutil.copy2(db_file, dist_path / "pos_data.sqlite3")
                    print("📋 تم نسخ قاعدة البيانات")
                
                return True
            else:
                print("❌ لم يتم العثور على ملف EXE")
                
        else:
            print("❌ فشل في إنشاء EXE:")
            if result.stdout:
                print("المخرجات:", result.stdout[-500:])  # آخر 500 حرف
            if result.stderr:
                print("الأخطاء:", result.stderr[-500:])   # آخر 500 حرف
                
        return False
        
    except Exception as e:
        print(f"❌ خطأ: {e}")
        return False

def cleanup():
    """تنظيف الملفات المؤقتة"""
    print("\n🧹 تنظيف الملفات المؤقتة...")
    
    to_remove = ["build", "*.spec"]
    
    # حذف مجلد build
    if os.path.exists("build"):
        shutil.rmtree("build")
        print("   🗑️ تم حذف مجلد build")
    
    # حذف ملفات spec
    import glob
    for spec_file in glob.glob("*.spec"):
        os.remove(spec_file)
        print(f"   🗑️ تم حذف {spec_file}")

def main():
    print("=" * 60)
    print("🏗️  إنشاء ملف EXE لنظام إدارة قطع الغيار")
    print("=" * 60)
    
    # تثبيت المتطلبات
    install_requirements()
    
    # إنشاء EXE
    success = create_exe()
    
    if success:
        print("\n🎉 تم إنشاء ملف EXE بنجاح!")
        print("\n📋 تعليمات الاستخدام:")
        print("1. انتقل إلى مجلد 'dist'")
        print("2. انسخ ملف 'نظام_قطع_الغيار.exe' إلى أي مكان")
        print("3. انسخ ملف 'pos_data.sqlite3' (إذا كان موجوداً) إلى نفس المكان")
        print("4. شغل ملف EXE مباشرة")
        print("\n💡 ملاحظة: الملف يحتوي على جميع المكتبات المطلوبة")
        
    else:
        print("\n❌ فشل في إنشاء ملف EXE")
        print("\n🔧 حلول محتملة:")
        print("1. تأكد من تثبيت Python بشكل صحيح")
        print("2. تأكد من وجود جميع ملفات المشروع")
        print("3. جرب تشغيل البرنامج عادي أولاً للتأكد من عمله")
        print("4. تأكد من وجود صلاحيات الكتابة في المجلد")
    
    # تنظيف
    cleanup()
    
    print(f"\n⏰ انتهت العملية!")

if __name__ == "__main__":
    main()
    input("\nاضغط Enter للإغلاق...")
