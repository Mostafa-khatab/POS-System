#!/usr/bin/env python3
"""
اختبار تحديث بيانات العملاء
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("🧪 اختبار تحديث بيانات العملاء")
    print("=" * 40)
    
    # Initialize database
    db.init_db()
    
    # Add a test customer
    customer_name = "عميل اختبار التحديث"
    result = db.add_customer(customer_name, "01111111111", "القاهرة", 0.0)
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
    
    # Test 1: Update using dictionary (new way)
    print(f"\n1️⃣ اختبار التحديث بالطريقة الجديدة (dictionary)...")
    success = db.update_customer(customer_name, {
        "phone": "02222222222",
        "address": "الجيزة",
        "current_debt": 50.0
    })
    
    if success:
        print("✅ نجح التحديث بالطريقة الجديدة")
        customer = db.get_customer_by_name(customer_name)
        print(f"   الهاتف الجديد: {customer.get('phone')}")
        print(f"   العنوان الجديد: {customer.get('address')}")
        print(f"   الديون الجديدة: {customer.get('current_debt')}")
        
        # Verify the data
        if (customer.get('phone') == "02222222222" and 
            customer.get('address') == "الجيزة" and 
            customer.get('current_debt') == 50.0):
            print("✅ البيانات صحيحة")
        else:
            print("❌ البيانات غير صحيحة!")
    else:
        print("❌ فشل التحديث بالطريقة الجديدة")
    
    # Test 2: Update using legacy way (old way)
    print(f"\n2️⃣ اختبار التحديث بالطريقة القديمة (legacy)...")
    success = db.update_customer(customer_name, "03333333333", "الإسكندرية", 100.0)
    
    if success:
        print("✅ نجح التحديث بالطريقة القديمة")
        customer = db.get_customer_by_name(customer_name)
        print(f"   الهاتف الجديد: {customer.get('phone')}")
        print(f"   العنوان الجديد: {customer.get('address')}")
        print(f"   الديون الجديدة: {customer.get('current_debt')}")
        
        # Verify the data
        if (customer.get('phone') == "03333333333" and 
            customer.get('address') == "الإسكندرية" and 
            customer.get('current_debt') == 100.0):
            print("✅ البيانات صحيحة")
        else:
            print("❌ البيانات غير صحيحة!")
            print(f"   متوقع: phone=03333333333, address=الإسكندرية, debt=100.0")
            print(f"   فعلي: phone={customer.get('phone')}, address={customer.get('address')}, debt={customer.get('current_debt')}")
    else:
        print("❌ فشل التحديث بالطريقة القديمة")
    
    # Test 3: Update individual fields
    print(f"\n3️⃣ اختبار تحديث حقل واحد فقط...")
    
    # Update only phone
    success = db.update_customer(customer_name, {"phone": "04444444444"})
    if success:
        customer = db.get_customer_by_name(customer_name)
        print(f"✅ تحديث الهاتف فقط: {customer.get('phone')}")
        print(f"   العنوان لم يتغير: {customer.get('address')}")
    else:
        print("❌ فشل في تحديث الهاتف فقط")
    
    # Update only address
    success = db.update_customer(customer_name, {"address": "أسوان"})
    if success:
        customer = db.get_customer_by_name(customer_name)
        print(f"✅ تحديث العنوان فقط: {customer.get('address')}")
        print(f"   الهاتف لم يتغير: {customer.get('phone')}")
    else:
        print("❌ فشل في تحديث العنوان فقط")
    
    # Clean up
    db.delete_customer(customer_name)
    print(f"\n🧹 تم حذف العميل التجريبي")
    
    print(f"\n🎉 انتهى اختبار تحديث العملاء!")

except Exception as e:
    print(f"❌ خطأ: {e}")
    import traceback
    traceback.print_exc()
