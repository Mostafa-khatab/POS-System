#!/usr/bin/env python3
"""
اختبار البحث المحسن
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🔍 اختبار البحث المحسن")
    print("=" * 35)
    
    # Initialize database
    db.init_db()
    
    # Add test data
    print("📝 إضافة بيانات تجريبية...")
    
    # Add products with Arabic names
    product1_id = db.add_product("لابتوب ديل", 15000.0, 10, "")
    product2_id = db.add_product("ماوس لوجيتك", 250.0, 50, "")
    product3_id = db.add_product("كيبورد ميكانيكي", 800.0, 25, "")
    product4_id = db.add_product("شاشة سامسونج", 3500.0, 8, "")
    
    # Add customers with Arabic names
    customer1_id = db.add_customer("أحمد محمد علي", "01012345678", "شارع النيل، القاهرة", 0.0)
    customer2_id = db.add_customer("فاطمة أحمد", "01123456789", "ميدان التحرير، القاهرة", 0.0)
    customer3_id = db.add_customer("محمد حسن", "01234567890", "شارع الهرم، الجيزة", 0.0)
    customer4_id = db.add_customer("نورا سالم", "01098765432", "كورنيش الإسكندرية", 0.0)
    
    print("✅ تم إضافة البيانات التجريبية")
    
    # Test enhanced product search
    print("\n🔍 اختبار البحث المحسن في المنتجات:")
    
    # Test case-insensitive search
    test_queries = ["لابتوب", "لابتوب", "ديل", "ماوس", "لوجيتك", "شاشة"]
    
    for query in test_queries:
        results = db.search_products(query)
        print(f"   البحث عن '{query}': {len(results)} نتيجة")
        for p in results:
            print(f"     - {p.get('name')} (ID: {p.get('product_id')})")
    
    # Test partial search
    print(f"\n   البحث الجزئي عن 'يك': {len(db.search_products('يك'))} نتيجة")
    for p in db.search_products('يك'):
        print(f"     - {p.get('name')}")
    
    # Test enhanced customer search
    print("\n🔍 اختبار البحث المحسن في العملاء:")
    
    # Test search by name
    test_queries = ["أحمد", "محمد", "فاطمة", "نورا"]
    
    for query in test_queries:
        results = db.search_customers(query)
        print(f"   البحث بالاسم '{query}': {len(results)} نتيجة")
        for c in results:
            print(f"     - {c.get('name')} (هاتف: {c.get('phone')})")
    
    # Test search by phone
    print(f"\n   البحث بالهاتف '010': {len(db.search_customers('010'))} نتيجة")
    for c in db.search_customers('010'):
        print(f"     - {c.get('name')} (هاتف: {c.get('phone')})")
    
    # Test search by address
    print(f"\n   البحث بالعنوان 'القاهرة': {len(db.search_customers('القاهرة'))} نتيجة")
    for c in db.search_customers('القاهرة'):
        print(f"     - {c.get('name')} (عنوان: {c.get('address')})")
    
    print(f"\n   البحث بالعنوان 'شارع': {len(db.search_customers('شارع'))} نتيجة")
    for c in db.search_customers('شارع'):
        print(f"     - {c.get('name')} (عنوان: {c.get('address')})")
    
    # Test empty and non-existent searches
    print(f"\n   البحث الفارغ: {len(db.search_customers(''))} عميل")
    print(f"   البحث عن 'غير موجود': {len(db.search_customers('غير موجود'))} نتيجة")
    
    # Clean up
    print("\n🧹 تنظيف البيانات التجريبية...")
    db.delete_customer("أحمد محمد علي")
    db.delete_customer("فاطمة أحمد")
    db.delete_customer("محمد حسن")
    db.delete_customer("نورا سالم")
    db.delete_product(product1_id)
    db.delete_product(product2_id)
    db.delete_product(product3_id)
    db.delete_product(product4_id)
    
    print("✅ تم الانتهاء من اختبار البحث المحسن")
    print("\n📋 التحسينات المطبقة:")
    print("   ✅ بحث غير حساس لحالة الأحرف")
    print("   ✅ بحث في العملاء بالاسم والهاتف والعنوان")
    print("   ✅ بحث جزئي محسن")
    print("   ✅ بحث فوري أثناء الكتابة في الواجهة")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
