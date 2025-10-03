#!/usr/bin/env python3
"""
سكريبت لمسح البيانات وتشغيل استيراد المنتجات
"""

import sys
import os

# إضافة مجلد src إلى المسار
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

# استيراد وحدة قاعدة البيانات
import db as db_layer

def clear_all_data():
    """مسح جميع البيانات من قاعدة البيانات"""
    print("🧹 بدء عملية مسح البيانات...")
    
    try:
        success = db_layer.clear_all_data()
        if success:
            print("✅ تم مسح جميع البيانات بنجاح!")
            return True
        else:
            print("❌ فشل في مسح البيانات!")
            return False
    except Exception as e:
        print(f"❌ خطأ في مسح البيانات: {e}")
        return False

def main():
    print("=" * 50)
    print("🗑️  مسح البيانات واستيراد المنتجات")
    print("=" * 50)
    
    # مسح البيانات
    if clear_all_data():
        print("\n📦 الآن يمكنك تشغيل سكريبت استيراد المنتجات:")
        print("python import_products.py")
        print("\nأو استخدم الأمر التالي:")
        print("cmd /c .\\.venv\\Scripts\\python.exe import_products.py")
    else:
        print("❌ لم يتم مسح البيانات بنجاح!")

if __name__ == "__main__":
    main()
