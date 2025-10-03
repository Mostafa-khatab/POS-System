#!/usr/bin/env python3
"""
سكريبت مبسط لإنشاء EXE
"""

import subprocess
import sys
import os

def install_pyinstaller():
    """تثبيت PyInstaller"""
    print("📦 تثبيت PyInstaller...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ تم تثبيت PyInstaller")
        return True
    except:
        print("❌ فشل في تثبيت PyInstaller")
        return False

def build_exe():
    """بناء EXE"""
    print("🔨 إنشاء ملف EXE...")
    
    # تأكد من وجود PyInstaller
    try:
        import PyInstaller
    except ImportError:
        if not install_pyinstaller():
            return False
    
    # أمر PyInstaller المبسط
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole", 
        "--name=نظام_قطع_الغيار",
        "--add-data=src;src",
        "main_standalone.py"
    ]
    
    try:
        print("🔄 تشغيل PyInstaller...")
        result = subprocess.run(cmd, check=True)
        print("✅ تم إنشاء EXE بنجاح!")
        print("📁 الملف موجود في مجلد dist/")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ فشل في إنشاء EXE: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🏗️ إنشاء ملف EXE للبرنامج")
    print("=" * 50)
    
    if build_exe():
        print("\n🎉 نجحت العملية!")
        print("📋 تعليمات:")
        print("1. ابحث عن الملف في مجلد dist/")
        print("2. انسخ الملف إلى أي مكان")
        print("3. شغل الملف مباشرة")
    else:
        print("\n❌ فشلت العملية!")
        
    input("\nاضغط Enter للإغلاق...")
