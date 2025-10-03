#!/usr/bin/env python3
"""
اختبار تسجيل الدخول
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🔐 اختبار تسجيل الدخول")
    print("=" * 30)
    
    # Test login
    username = "admin"
    password = "admin123"
    
    print(f"👤 اسم المستخدم: {username}")
    print(f"🔑 كلمة المرور: {password}")
    print()
    
    if db.verify_admin_password(username, password):
        print("✅ تم تسجيل الدخول بنجاح!")
        print("🎉 يمكنك الآن استخدام التطبيق")
    else:
        print("❌ فشل في تسجيل الدخول")
        
        # Debug info
        conn = db._connect()
        cur = conn.execute("SELECT username, password FROM admin WHERE username=?", (username,))
        admin_row = cur.fetchone()
        
        if admin_row:
            stored_password = admin_row[1]
            print(f"🔍 كلمة المرور المحفوظة: {stored_password}")
            print(f"🔍 نوع البيانات: {type(stored_password)}")
            
            if isinstance(stored_password, bytes):
                try:
                    decoded = stored_password.decode('utf-8')
                    print(f"🔍 كلمة المرور بعد فك التشفير: {decoded}")
                    if decoded == password:
                        print("✅ كلمة المرور متطابقة (مشكلة في دالة التحقق)")
                    else:
                        print("❌ كلمة المرور غير متطابقة")
                except:
                    print("❌ فشل في فك تشفير كلمة المرور")
        else:
            print("❌ المدير غير موجود في قاعدة البيانات")
        
        conn.close()

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
