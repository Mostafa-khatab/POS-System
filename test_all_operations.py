#!/usr/bin/env python3
"""
اختبار شامل لجميع العمليات في SQLite
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🧪 اختبار شامل لعمليات قاعدة البيانات")
    print("=" * 50)
    
    # Initialize database
    print("1️⃣ تهيئة قاعدة البيانات...")
    if db.init_db():
        print("✅ تم تهيئة قاعدة البيانات")
    else:
        print("❌ فشل في تهيئة قاعدة البيانات")
        sys.exit(1)
    
    # Test admin login
    print("\n2️⃣ اختبار تسجيل الدخول...")
    if db.verify_admin_password("admin", "admin123"):
        print("✅ تسجيل الدخول يعمل")
    else:
        print("❌ فشل في تسجيل الدخول")
    
    # Test products
    print("\n3️⃣ اختبار المنتجات...")
    
    # Add products
    product1_id = db.add_product("منتج تجريبي 1", 50.0, 100, "")
    product2_id = db.add_product("منتج تجريبي 2", 25.0, 200, "")
    
    if product1_id and product2_id:
        print("✅ إضافة المنتجات تعمل")
    else:
        print("❌ فشل في إضافة المنتجات")
    
    # Search products
    products = db.search_products("")
    print(f"✅ تم العثور على {len(products)} منتج")
    
    # Update product
    if db.update_product(product1_id, "منتج محدث", 60.0, 90, ""):
        print("✅ تحديث المنتج يعمل")
    else:
        print("❌ فشل في تحديث المنتج")
    
    # Test customers
    print("\n4️⃣ اختبار العملاء...")
    
    # Add customers
    customer1_id = db.add_customer("عميل تجريبي 1", "01234567890", "القاهرة", 0.0)
    customer2_id = db.add_customer("عميل تجريبي 2", "01987654321", "الجيزة", 0.0)
    
    if customer1_id and customer2_id:
        print("✅ إضافة العملاء تعمل")
    else:
        print("❌ فشل في إضافة العملاء")
    
    # Search customers
    customers = db.search_customers("")
    print(f"✅ تم العثور على {len(customers)} عميل")
    
    # Update customer
    if db.update_customer("عميل تجريبي 1", {"phone": "01111111111", "address": "الإسكندرية", "current_debt": 0.0}):
        print("✅ تحديث العميل يعمل")
    else:
        print("❌ فشل في تحديث العميل")
    
    # Test invoices
    print("\n5️⃣ اختبار الفواتير...")
    
    # Create invoice
    invoice_items = [
        {
            "product_id": product1_id,
            "name": "منتج محدث",
            "qty": 2,
            "price": 60.0
        },
        {
            "product_id": product2_id,
            "name": "منتج تجريبي 2",
            "qty": 3,
            "price": 25.0
        }
    ]
    
    invoice_total = 2 * 60.0 + 3 * 25.0  # 195.0
    invoice_id = db.add_invoice("عميل تجريبي 1", invoice_items, invoice_total)
    
    if invoice_id:
        print(f"✅ إنشاء الفاتورة يعمل (رقم الفاتورة: {invoice_id})")
    else:
        print("❌ فشل في إنشاء الفاتورة")
    
    # Get invoice
    invoice = db.get_invoice_by_id(invoice_id)
    if invoice and 'items' in invoice:
        print(f"✅ استرجاع الفاتورة يعمل (عدد الأصناف: {len(invoice['items'])})")
    else:
        print("❌ فشل في استرجاع الفاتورة")
    
    # Test payments
    print("\n6️⃣ اختبار الدفعات...")
    
    # Add payment
    if db.add_payment_to_invoice(invoice_id, 100.0):
        print("✅ إضافة دفعة تعمل")
    else:
        print("❌ فشل في إضافة دفعة")
    
    # Mark as paid
    if db.mark_invoice_paid(invoice_id):
        print("✅ تسديد الفاتورة يعمل")
    else:
        print("❌ فشل في تسديد الفاتورة")
    
    # Test customer debt
    print("\n7️⃣ اختبار ديون العملاء...")
    
    customer = db.get_customer_by_name("عميل تجريبي 1")
    if customer:
        print(f"✅ ديون العميل: {customer.get('current_debt', 0)} جنيه")
    else:
        print("❌ فشل في الحصول على بيانات العميل")
    
    # Test delete operations (most problematic)
    print("\n8️⃣ اختبار عمليات الحذف...")
    
    # Delete invoice (should restore product quantities)
    if db.delete_invoice(invoice_id):
        print("✅ حذف الفاتورة يعمل")
    else:
        print("❌ فشل في حذف الفاتورة")
    
    # Delete customer (should work now since invoice is deleted)
    if db.delete_customer("عميل تجريبي 2"):
        print("✅ حذف العميل يعمل")
    else:
        print("❌ فشل في حذف العميل")
    
    # Delete product
    if db.delete_product(product2_id):
        print("✅ حذف المنتج يعمل")
    else:
        print("❌ فشل في حذف المنتج")
    
    # Final status
    print("\n📊 الحالة النهائية:")
    final_products = db.get_products()
    final_customers = db.get_customers()
    final_invoices = db.get_invoices()
    
    print(f"   المنتجات: {len(final_products)}")
    print(f"   العملاء: {len(final_customers)}")
    print(f"   الفواتير: {len(final_invoices)}")
    
    print(f"\n📁 ملف قاعدة البيانات: {db._DB_PATH}")
    if os.path.exists(db._DB_PATH):
        size = os.path.getsize(db._DB_PATH)
        print(f"📊 حجم الملف: {size} bytes")
    
    print("\n🎉 انتهى الاختبار الشامل!")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
