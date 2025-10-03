#!/usr/bin/env python3
"""
اختبار تغيير حالة دفع الفاتورة
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🧪 اختبار تغيير حالة دفع الفاتورة")
    print("=" * 40)
    
    # Initialize database
    db.init_db()
    
    # Add test data
    print("📝 إضافة بيانات تجريبية...")
    
    # Add product
    product_id = db.add_product("منتج اختبار", 100.0, 50, "")
    if not product_id:
        print("❌ فشل في إضافة المنتج")
        sys.exit(1)
    
    print(f"✅ تم إضافة المنتج برقم: {product_id}")
    
    # Add customer
    customer_name = "عميل اختبار"
    customer_result = db.add_customer(customer_name, "01111111111", "القاهرة", 0.0)
    if not customer_result:
        print("❌ فشل في إضافة العميل")
        sys.exit(1)
    
    print(f"✅ تم إضافة العميل: {customer_name}")
    
    # Verify customer exists
    customer = db.get_customer_by_name(customer_name)
    if not customer:
        print("❌ العميل غير موجود في قاعدة البيانات")
        sys.exit(1)
    
    # Verify product exists
    product = db.get_product_by_id(product_id)
    if not product:
        print("❌ المنتج غير موجود في قاعدة البيانات")
        sys.exit(1)
    
    print(f"✅ تم التحقق من وجود المنتج: {product.get('name')}")
    
    # Create invoice
    items = [{"product_id": product_id, "name": "منتج اختبار", "qty": 5, "price": 100.0}]
    invoice_id = db.add_invoice(customer_name, items, 500.0)
    
    if not invoice_id or invoice_id == 0:
        print("❌ فشل في إنشاء الفاتورة")
        sys.exit(1)
    
    print(f"✅ تم إنشاء الفاتورة رقم: {invoice_id}")
    
    # Get invoice details
    invoice = db.get_invoice_by_id(invoice_id)
    if not invoice:
        print("❌ لم يتم العثور على الفاتورة")
        sys.exit(1)
        
    print(f"📋 حالة الفاتورة الأولية: {'مدفوعة' if invoice.get('paid') else 'غير مدفوعة'}")
    
    # Test update_invoice_payment_status function
    print(f"\n🔄 اختبار تغيير حالة الدفع...")
    
    # Mark as paid
    success = db.update_invoice_payment_status(invoice_id, True)
    if success:
        print("✅ تم تحديث الفاتورة إلى مدفوعة")
        invoice = db.get_invoice_by_id(invoice_id)
        print(f"   الحالة الجديدة: {'مدفوعة' if invoice.get('paid') else 'غير مدفوعة'}")
    else:
        print("❌ فشل في تحديث الفاتورة إلى مدفوعة")
    
    # Mark as unpaid
    success = db.update_invoice_payment_status(invoice_id, False)
    if success:
        print("✅ تم تحديث الفاتورة إلى غير مدفوعة")
        invoice = db.get_invoice_by_id(invoice_id)
        print(f"   الحالة الجديدة: {'مدفوعة' if invoice.get('paid') else 'غير مدفوعة'}")
    else:
        print("❌ فشل في تحديث الفاتورة إلى غير مدفوعة")
    
    # Test mark_invoice_paid function
    print(f"\n🔄 اختبار دالة mark_invoice_paid...")
    success = db.mark_invoice_paid(invoice_id)
    if success:
        print("✅ تم تسديد الفاتورة")
        invoice = db.get_invoice_by_id(invoice_id)
        print(f"   الحالة النهائية: {'مدفوعة' if invoice.get('paid') else 'غير مدفوعة'}")
    else:
        print("❌ فشل في تسديد الفاتورة")
    
    # Clean up
    print(f"\n🧹 تنظيف البيانات التجريبية...")
    db.delete_customer(customer_name)
    db.delete_product(product_id)
    
    print("✅ تم الانتهاء من اختبار حالة دفع الفاتورة")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
