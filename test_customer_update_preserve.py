#!/usr/bin/env python3
"""
اختبار تحديث العملاء مع الحفاظ على البيانات الموجودة
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🧪 اختبار تحديث العملاء مع الحفاظ على البيانات")
    print("=" * 50)
    
    # Initialize database
    db.init_db()
    
    # Add a test customer with complete data
    customer_name = "عميل اختبار الحفظ"
    original_phone = "01111111111"
    original_address = "القاهرة الأصلية"
    original_debt = 100.0
    
    result = db.add_customer(customer_name, original_phone, original_address, original_debt)
    if result:
        print("✅ تم إضافة العميل للاختبار")
    else:
        print("❌ فشل في إضافة العميل")
        sys.exit(1)
    
    # Get initial customer data
    customer = db.get_customer_by_name(customer_name)
    print(f"📋 البيانات الأولية:")
    print(f"   الاسم: {customer.get('name')}")
    print(f"   الهاتف: {customer.get('phone')}")
    print(f"   العنوان: {customer.get('address')}")
    print(f"   الديون: {customer.get('current_debt')}")
    
    # Test 1: Update only phone number
    print(f"\n1️⃣ اختبار تحديث الرقم فقط...")
    new_phone = "02222222222"
    success = db.update_customer(customer_name, {"phone": new_phone})
    
    if success:
        customer = db.get_customer_by_name(customer_name)
        print(f"✅ تم تحديث الرقم")
        print(f"   الهاتف الجديد: {customer.get('phone')}")
        print(f"   العنوان: {customer.get('address')} (يجب أن يبقى: {original_address})")
        print(f"   الديون: {customer.get('current_debt')} (يجب أن تبقى: {original_debt})")
        
        # Verify data preservation
        if (customer.get('phone') == new_phone and 
            customer.get('address') == original_address and 
            customer.get('current_debt') == original_debt):
            print("✅ تم الحفاظ على البيانات الأخرى")
        else:
            print("❌ فُقدت بعض البيانات!")
            print(f"   متوقع: phone={new_phone}, address={original_address}, debt={original_debt}")
            print(f"   فعلي: phone={customer.get('phone')}, address={customer.get('address')}, debt={customer.get('current_debt')}")
    else:
        print("❌ فشل في تحديث الرقم")
    
    # Test 2: Update only address
    print(f"\n2️⃣ اختبار تحديث العنوان فقط...")
    new_address = "الإسكندرية الجديدة"
    success = db.update_customer(customer_name, {"address": new_address})
    
    if success:
        customer = db.get_customer_by_name(customer_name)
        print(f"✅ تم تحديث العنوان")
        print(f"   الهاتف: {customer.get('phone')} (يجب أن يبقى: {new_phone})")
        print(f"   العنوان الجديد: {customer.get('address')}")
        print(f"   الديون: {customer.get('current_debt')} (يجب أن تبقى: {original_debt})")
        
        # Verify data preservation
        if (customer.get('phone') == new_phone and 
            customer.get('address') == new_address and 
            customer.get('current_debt') == original_debt):
            print("✅ تم الحفاظ على البيانات الأخرى")
        else:
            print("❌ فُقدت بعض البيانات!")
    else:
        print("❌ فشل في تحديث العنوان")
    
    # Test 3: Update only debt
    print(f"\n3️⃣ اختبار تحديث الديون فقط...")
    new_debt = 250.0
    success = db.update_customer(customer_name, {"current_debt": new_debt})
    
    if success:
        customer = db.get_customer_by_name(customer_name)
        print(f"✅ تم تحديث الديون")
        print(f"   الهاتف: {customer.get('phone')} (يجب أن يبقى: {new_phone})")
        print(f"   العنوان: {customer.get('address')} (يجب أن يبقى: {new_address})")
        print(f"   الديون الجديدة: {customer.get('current_debt')}")
        
        # Verify data preservation
        if (customer.get('phone') == new_phone and 
            customer.get('address') == new_address and 
            customer.get('current_debt') == new_debt):
            print("✅ تم الحفاظ على البيانات الأخرى")
        else:
            print("❌ فُقدت بعض البيانات!")
    else:
        print("❌ فشل في تحديث الديون")
    
    # Test 4: Update multiple fields
    print(f"\n4️⃣ اختبار تحديث عدة حقول معاً...")
    final_phone = "03333333333"
    final_address = "أسوان النهائية"
    success = db.update_customer(customer_name, {
        "phone": final_phone,
        "address": final_address
    })
    
    if success:
        customer = db.get_customer_by_name(customer_name)
        print(f"✅ تم تحديث عدة حقول")
        print(f"   الهاتف الجديد: {customer.get('phone')}")
        print(f"   العنوان الجديد: {customer.get('address')}")
        print(f"   الديون: {customer.get('current_debt')} (يجب أن تبقى: {new_debt})")
        
        # Verify data preservation
        if (customer.get('phone') == final_phone and 
            customer.get('address') == final_address and 
            customer.get('current_debt') == new_debt):
            print("✅ تم الحفاظ على الديون غير المُحدثة")
        else:
            print("❌ فُقدت بعض البيانات!")
    else:
        print("❌ فشل في تحديث عدة حقول")
    
    # Clean up
    db.delete_customer(customer_name)
    print(f"\n🧹 تم حذف العميل التجريبي")
    
    print(f"\n🎉 انتهى اختبار الحفاظ على البيانات!")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
