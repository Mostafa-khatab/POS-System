#!/usr/bin/env python3
"""
اختبار دوال البحث
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🔍 اختبار دوال البحث")
    print("=" * 30)
    
    # Initialize database
    db.init_db()
    
    # Add test data
    print("📝 إضافة بيانات تجريبية...")
    
    # Add products
    product1_id = db.add_product("منتج تجريبي 1", 100.0, 50, "")
    product2_id = db.add_product("منتج آخر", 200.0, 30, "")
    product3_id = db.add_product("سلعة مختلفة", 150.0, 20, "")
    
    # Add customers
    customer1_id = db.add_customer("أحمد محمد", "01111111111", "القاهرة", 0.0)
    customer2_id = db.add_customer("محمد علي", "02222222222", "الجيزة", 0.0)
    customer3_id = db.add_customer("فاطمة أحمد", "03333333333", "الإسكندرية", 0.0)
    
    print("✅ تم إضافة البيانات التجريبية")
    
    # Test product search
    print("\n🔍 اختبار البحث في المنتجات:")
    
    # Search all products
    all_products = db.search_products("")
    print(f"   جميع المنتجات: {len(all_products)} منتج")
    for p in all_products:
        print(f"     - {p.get('name')} (ID: {p.get('product_id')})")
    
    # Search by partial name
    search_results = db.search_products("منتج")
    print(f"\n   البحث عن 'منتج': {len(search_results)} نتيجة")
    for p in search_results:
        print(f"     - {p.get('name')} (ID: {p.get('product_id')})")
    
    # Search by ID
    if product1_id:
        id_results = db.search_products(str(product1_id))
        print(f"\n   البحث بالرقم '{product1_id}': {len(id_results)} نتيجة")
        for p in id_results:
            print(f"     - {p.get('name')} (ID: {p.get('product_id')})")
    
    # Test customer search
    print("\n🔍 اختبار البحث في العملاء:")
    
    # Search all customers
    all_customers = db.search_customers("")
    print(f"   جميع العملاء: {len(all_customers)} عميل")
    for c in all_customers:
        print(f"     - {c.get('name')} (هاتف: {c.get('phone')})")
    
    # Search by partial name
    search_results = db.search_customers("أحمد")
    print(f"\n   البحث عن 'أحمد': {len(search_results)} نتيجة")
    for c in search_results:
        print(f"     - {c.get('name')} (هاتف: {c.get('phone')})")
    
    # Search by partial name (different)
    search_results = db.search_customers("محمد")
    print(f"\n   البحث عن 'محمد': {len(search_results)} نتيجة")
    for c in search_results:
        print(f"     - {c.get('name')} (هاتف: {c.get('phone')})")
    
    # Test case sensitivity
    search_results = db.search_customers("أحمد")
    print(f"\n   البحث عن 'أحمد' (أحرف كبيرة): {len(search_results)} نتيجة")
    for c in search_results:
        print(f"     - {c.get('name')} (هاتف: {c.get('phone')})")
    
    # Test empty search
    empty_results = db.search_customers("غير موجود")
    print(f"\n   البحث عن 'غير موجود': {len(empty_results)} نتيجة")
    
    # Clean up
    print("\n🧹 تنظيف البيانات التجريبية...")
    db.delete_customer("أحمد محمد")
    db.delete_customer("محمد علي") 
    db.delete_customer("فاطمة أحمد")
    db.delete_product(product1_id)
    db.delete_product(product2_id)
    db.delete_product(product3_id)
    
    print("✅ تم الانتهاء من اختبار البحث")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
