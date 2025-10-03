#!/usr/bin/env python3
"""
اختبار سريع للعمليات الأساسية
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🔧 اختبار العمليات الأساسية...")
    
    # Initialize
    db.init_db()
    print("✅ تم تهيئة قاعدة البيانات")
    
    # Test adding customer
    result = db.add_customer("عميل اختبار", "01234567890", "القاهرة", 0.0)
    print(f"إضافة عميل: {result}")
    
    # Test getting customers
    customers = db.get_customers()
    print(f"عدد العملاء: {len(customers)}")
    
    # Test deleting customer (this was failing)
    if customers:
        customer_name = customers[0]['name']
        result = db.delete_customer(customer_name)
        print(f"حذف العميل '{customer_name}': {result}")
    
    print("✅ الاختبار مكتمل")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
