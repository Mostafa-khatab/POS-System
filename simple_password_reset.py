#!/usr/bin/env python3
"""
إعادة تعيين كلمة مرور المدير بدون bcrypt (للاختبار)
"""

import sqlite3
import os

# Database path
db_path = "pos_data.sqlite3"

print("🔧 إعادة تعيين كلمة مرور المدير")
print("=" * 40)

try:
    # Create/connect to database
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # Create admin table if not exists
    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            username TEXT PRIMARY KEY,
            password BLOB NOT NULL
        );
    """)
    
    # For testing, we'll use a simple password (NOT SECURE - only for testing)
    simple_password = "admin123"
    
    # Check if admin exists
    cur = conn.execute("SELECT username FROM admin WHERE username=?", ("admin",))
    existing_admin = cur.fetchone()
    
    if existing_admin:
        print("👤 تحديث كلمة مرور المدير الموجود...")
        conn.execute("UPDATE admin SET password=? WHERE username=?", (simple_password.encode(), "admin"))
    else:
        print("👤 إنشاء مدير جديد...")
        conn.execute("INSERT INTO admin(username, password) VALUES(?, ?)", ("admin", simple_password.encode()))
    
    conn.commit()
    
    # Verify
    cur = conn.execute("SELECT username, password FROM admin WHERE username=?", ("admin",))
    admin_row = cur.fetchone()
    
    if admin_row:
        stored_password = admin_row[1].decode() if isinstance(admin_row[1], bytes) else str(admin_row[1])
        print("✅ تم إنشاء/تحديث المدير بنجاح!")
        print()
        print("📋 بيانات تسجيل الدخول:")
        print("   اسم المستخدم: admin")
        print("   كلمة المرور: admin123")
        print()
        print("⚠️  ملاحظة: هذا حل مؤقت للاختبار")
        print("⚠️  لاستخدام التشفير الآمن، قم بتثبيت: pip install bcrypt")
    else:
        print("❌ فشل في إنشاء المدير")
    
    conn.close()
    
    # Show database info
    if os.path.exists(db_path):
        size = os.path.getsize(db_path)
        print(f"📁 ملف قاعدة البيانات: {os.path.abspath(db_path)}")
        print(f"📊 حجم الملف: {size} bytes")
        
        # Show all tables
        conn = sqlite3.connect(db_path)
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cur.fetchall()
        print(f"📋 الجداول الموجودة: {[table[0] for table in tables]}")
        conn.close()
    
    print("\n🚀 يمكنك الآن تشغيل التطبيق وتسجيل الدخول")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
