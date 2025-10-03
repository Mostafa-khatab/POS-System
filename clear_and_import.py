#!/usr/bin/env python3
"""
سكريبت لمسح البيانات الموجودة وتشغيل استيراد المنتجات
"""

import sys
import os

# إضافة مجلد src إلى المسار
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src import db as db_layer

def main():
    print("🧹 بدء عملية مسح البيانات...")
    
    # مسح جميع البيانات الموجودة
    success = db_layer.clear_all_data()
    
    if not success:
        print("❌ فشل في مسح البيانات!")
        return
    
    print("📦 بدء استيراد المنتجات...")
    
    # تشغيل سكريبت استيراد المنتجات
    try:
        import subprocess
        result = subprocess.run([sys.executable, "import_products.py"], 
                              cwd=os.path.dirname(__file__),
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ تم استيراد المنتجات بنجاح!")
            print(result.stdout)
        else:
            print("❌ فشل في استيراد المنتجات:")
            print(result.stderr)
            
    except Exception as e:
        print(f"❌ خطأ في تشغيل سكريبت الاستيراد: {e}")

if __name__ == "__main__":
    main()
