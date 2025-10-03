#!/usr/bin/env python3
"""
إعادة تعيين كلمة مرور المدير
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    import bcrypt
    
    print("🔧 إعادة تعيين كلمة مرور المدير")
    print("=" * 40)
    
    # Initialize database
    print("📝 تهيئة قاعدة البيانات...")
    if not db.init_db():
        print("❌ فشل في تهيئة قاعدة البيانات")
        sys.exit(1)
    
    print("✅ تم تهيئة قاعدة البيانات")
    
    # Get connection
    conn = db._connect()
    
    # Check if admin exists
    cur = conn.execute("SELECT username FROM admin WHERE username=?", ("admin",))
    existing_admin = cur.fetchone()
    
    if existing_admin:
        print("👤 المدير موجود، سيتم تحديث كلمة المرور...")
        # Update existing admin
        hashed_password = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
        conn.execute("UPDATE admin SET password=? WHERE username=?", (hashed_password, "admin"))
    else:
        print("👤 إنشاء مدير جديد...")
        # Create new admin
        hashed_password = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
        conn.execute("INSERT INTO admin(username, password) VALUES(?, ?)", ("admin", hashed_password))
    
    conn.commit()
    
    # Test the password
    print("🔍 اختبار كلمة المرور...")
    if db.verify_admin_password("admin", "admin123"):
        print("✅ تم تعيين كلمة المرور بنجاح!")
        print()
        print("📋 بيانات تسجيل الدخول:")
        print("   اسم المستخدم: admin")
        print("   كلمة المرور: admin123")
        print()
        print("⚠️  تأكد من تغيير كلمة المرور بعد تسجيل الدخول")
    else:
        print("❌ فشل في التحقق من كلمة المرور")
        
        # Debug info
        cur = conn.execute("SELECT username, password FROM admin WHERE username=?", ("admin",))
        admin_row = cur.fetchone()
        if admin_row:
            print(f"🔍 المدير موجود في قاعدة البيانات: {admin_row[0]}")
            print(f"🔍 طول كلمة المرور المشفرة: {len(admin_row[1])} bytes")
        else:
            print("❌ المدير غير موجود في قاعدة البيانات")
    
    conn.close()
    
    # Show database file info
    if os.path.exists(db._DB_PATH):
        size = os.path.getsize(db._DB_PATH)
        print(f"📁 ملف قاعدة البيانات: {db._DB_PATH}")
        print(f"📊 حجم الملف: {size} bytes")
    else:
        print("❌ ملف قاعدة البيانات غير موجود")

except ImportError as e:
    print(f"❌ خطأ في الاستيراد: {e}")
    print("تأكد من تثبيت المكتبات المطلوبة:")
    print("pip install bcrypt")
    sys.exit(1)
except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
