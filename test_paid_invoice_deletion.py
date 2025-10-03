#!/usr/bin/env python3
"""
اختبار حذف العملاء مع الفواتير المدفوعة وغير المدفوعة
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🧪 اختبار حذف العملاء والفواتير المدفوعة")
    print("=" * 50)
    
    # Initialize database
    db.init_db()
    
    # Add test products
    product1_id = db.add_product("منتج اختبار 1", 100.0, 50, "")
    product2_id = db.add_product("منتج اختبار 2", 200.0, 30, "")
    
    print(f"✅ تم إضافة المنتجات")
    print(f"   منتج 1: الكمية = 50")
    print(f"   منتج 2: الكمية = 30")
    
    # Add test customer
    customer_name = "عميل اختبار الحذف"
    db.add_customer(customer_name, "01234567890", "القاهرة", 0.0)
    print(f"✅ تم إضافة العميل: {customer_name}")
    
    # Create first invoice (will be paid)
    invoice1_items = [
        {"product_id": product1_id, "name": "منتج اختبار 1", "qty": 5, "price": 100.0}
    ]
    invoice1_id = db.add_invoice(customer_name, invoice1_items, 500.0)
    print(f"✅ تم إنشاء الفاتورة الأولى: {invoice1_id} (500 جنيه)")
    
    # Check product quantities after first invoice
    product1 = db.get_product_by_id(product1_id)
    print(f"   كمية المنتج 1 بعد الفاتورة الأولى: {product1['quantity']} (كان 50)")
    
    # Pay the first invoice
    db.mark_invoice_paid(invoice1_id)
    print(f"✅ تم تسديد الفاتورة الأولى")
    
    # Create second invoice (will remain unpaid)
    invoice2_items = [
        {"product_id": product2_id, "name": "منتج اختبار 2", "qty": 3, "price": 200.0}
    ]
    invoice2_id = db.add_invoice(customer_name, invoice2_items, 600.0)
    print(f"✅ تم إنشاء الفاتورة الثانية: {invoice2_id} (600 جنيه - غير مدفوعة)")
    
    # Check product quantities after second invoice
    product2 = db.get_product_by_id(product2_id)
    print(f"   كمية المنتج 2 بعد الفاتورة الثانية: {product2['quantity']} (كان 30)")
    
    # Check customer debt
    customer = db.get_customer_by_name(customer_name)
    print(f"   ديون العميل: {customer.get('current_debt', 0)} جنيه")
    
    print(f"\n📋 الوضع قبل حذف العميل:")
    print(f"   منتج 1: كمية = {db.get_product_by_id(product1_id)['quantity']} (مباع منه 5 ومدفوع)")
    print(f"   منتج 2: كمية = {db.get_product_by_id(product2_id)['quantity']} (مباع منه 3 وغير مدفوع)")
    print(f"   فاتورة 1: مدفوعة")
    print(f"   فاتورة 2: غير مدفوعة")
    
    # Now delete the customer
    print(f"\n🗑️ حذف العميل...")
    success = db.delete_customer(customer_name)
    
    if success:
        print(f"✅ تم حذف العميل بنجاح")
        
        # Check product quantities after deletion
        product1_after = db.get_product_by_id(product1_id)
        product2_after = db.get_product_by_id(product2_id)
        
        print(f"\n📊 النتائج بعد حذف العميل:")
        print(f"   منتج 1: كمية = {product1_after['quantity']} (يجب أن تبقى 45 - لأن الفاتورة مدفوعة)")
        print(f"   منتج 2: كمية = {product2_after['quantity']} (يجب أن ترجع إلى 30 - لأن الفاتورة غير مدفوعة)")
        
        # Verify the logic
        if product1_after['quantity'] == 45:
            print(f"✅ صحيح: المنتج 1 لم تُسترد كميته (فاتورة مدفوعة)")
        else:
            print(f"❌ خطأ: المنتج 1 كميته {product1_after['quantity']} بدلاً من 45")
        
        if product2_after['quantity'] == 30:
            print(f"✅ صحيح: المنتج 2 تم استرداد كميته (فاتورة غير مدفوعة)")
        else:
            print(f"❌ خطأ: المنتج 2 كميته {product2_after['quantity']} بدلاً من 30")
        
    else:
        print(f"❌ فشل في حذف العميل")
    
    # Clean up
    db.delete_product(product1_id)
    db.delete_product(product2_id)
    print(f"\n🧹 تم تنظيف البيانات التجريبية")
    
    print(f"\n🎉 انتهى الاختبار!")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
