#!/usr/bin/env python3
"""
إصلاح مشاكل قاعدة البيانات
"""

import sqlite3
import os
from datetime import datetime

def fix_database():
    """إصلاح مشاكل قاعدة البيانات"""
    
    db_path = "pos_data.sqlite3"
    
    print("🔧 إصلاح مشاكل قاعدة البيانات...")
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        
        # Disable foreign keys temporarily for cleanup
        conn.execute("PRAGMA foreign_keys = OFF;")
        
        print("1️⃣ تنظيف البيانات التالفة...")
        
        # Clean up any orphaned invoice_items
        conn.execute("""
            DELETE FROM invoice_items 
            WHERE invoice_id NOT IN (SELECT invoice_id FROM invoices)
        """)
        
        # Clean up any invoices with invalid customer names
        conn.execute("""
            DELETE FROM invoices 
            WHERE customer_name NOT IN (SELECT name FROM customers)
        """)
        
        print("2️⃣ إعادة تفعيل القيود...")
        
        # Re-enable foreign keys
        conn.execute("PRAGMA foreign_keys = ON;")
        
        # Test foreign key constraints
        conn.execute("PRAGMA foreign_key_check;")
        
        conn.commit()
        
        print("3️⃣ اختبار العمليات الأساسية...")
        
        # Test adding a customer
        try:
            conn.execute(
                "INSERT OR IGNORE INTO customers(name, phone, address, current_debt) VALUES(?, ?, ?, ?)",
                ("عميل اختبار", "01234567890", "القاهرة", 0.0)
            )
            print("✅ إضافة العملاء تعمل")
        except Exception as e:
            print(f"❌ مشكلة في إضافة العملاء: {e}")
        
        # Test deleting the customer (should work if no invoices)
        try:
            cur = conn.execute("DELETE FROM customers WHERE name=?", ("عميل اختبار",))
            if cur.rowcount > 0:
                print("✅ حذف العملاء يعمل")
            else:
                print("ℹ️  العميل غير موجود للحذف")
        except Exception as e:
            print(f"❌ مشكلة في حذف العملاء: {e}")
        
        conn.commit()
        conn.close()
        
        print("4️⃣ إعادة إنشاء الفهارس...")
        
        # Recreate indexes
        conn = sqlite3.connect(db_path)
        conn.execute("REINDEX;")
        conn.execute("VACUUM;")
        conn.close()
        
        print("✅ تم إصلاح قاعدة البيانات بنجاح!")
        
        # Show database info
        if os.path.exists(db_path):
            size = os.path.getsize(db_path)
            print(f"📁 ملف قاعدة البيانات: {os.path.abspath(db_path)}")
            print(f"📊 حجم الملف: {size} bytes")
            
            # Show table counts
            conn = sqlite3.connect(db_path)
            
            tables = ['products', 'customers', 'invoices', 'invoice_items']
            for table in tables:
                try:
                    cur = conn.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cur.fetchone()[0]
                    print(f"📋 {table}: {count} سجل")
                except:
                    print(f"❌ جدول {table} غير موجود")
            
            conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ خطأ في إصلاح قاعدة البيانات: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    fix_database()
