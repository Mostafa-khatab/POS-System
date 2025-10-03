#!/usr/bin/env python3
"""
اختبار نهائي شامل لنظام نقاط البيع
"""

import sys
import os
from pathlib import Path
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src import db

def test_complete_system():
    """اختبار شامل للنظام"""
    print("🚀 اختبار نهائي شامل لنظام نقاط البيع")
    print("=" * 60)
    
    results = []
    
    # 1. اختبار قاعدة البيانات
    print("\n📊 اختبار قاعدة البيانات...")
    try:
        db.init_db()
        products = db.get_all_products()
        customers = db.get_all_customers()
        invoices = db.get_all_invoices()
        
        print(f"✅ المنتجات: {len(products)} منتج")
        print(f"✅ العملاء: {len(customers)} عميل")
        print(f"✅ الفواتير: {len(invoices)} فاتورة")
        results.append("قاعدة البيانات: ✅ تعمل بشكل صحيح")
    except Exception as e:
        print(f"❌ خطأ في قاعدة البيانات: {e}")
        results.append("قاعدة البيانات: ❌ خطأ")
    
    # 2. اختبار استيراد الواجهة
    print("\n🖥️ اختبار واجهة المستخدم...")
    try:
        from src.ui import DashboardPage, ProductsPage, CustomersPage, InvoicesPage
        from src.main import MainWindow
        print("✅ تم استيراد جميع مكونات الواجهة")
        results.append("واجهة المستخدم: ✅ جاهزة")
    except Exception as e:
        print(f"❌ خطأ في واجهة المستخدم: {e}")
        results.append("واجهة المستخدم: ❌ خطأ")
    
    # 3. اختبار عمليات المنتجات
    print("\n🛍️ اختبار عمليات المنتجات...")
    try:
        # البحث عن منتج
        search_results = db.search_products("تيل")
        print(f"✅ البحث: وُجد {len(search_results)} منتج")
        
        # إضافة منتج تجريبي
        test_id = db.add_product("منتج تجريبي", 50.0, 5, "")
        if test_id > 0:
            print("✅ إضافة منتج: نجح")
            # حذف المنتج التجريبي
            db.delete_product(test_id)
            print("✅ حذف منتج: نجح")
        
        results.append("عمليات المنتجات: ✅ تعمل بشكل صحيح")
    except Exception as e:
        print(f"❌ خطأ في عمليات المنتجات: {e}")
        results.append("عمليات المنتجات: ❌ خطأ")
    
    # 4. اختبار عمليات العملاء
    print("\n👤 اختبار عمليات العملاء...")
    try:
        # إضافة عميل تجريبي
        test_customer_id = db.add_customer("عميل تجريبي", "01234567890", "عنوان تجريبي")
        if test_customer_id > 0:
            print("✅ إضافة عميل: نجح")
            # حذف العميل التجريبي
            db.delete_customer(test_customer_id)
            print("✅ حذف عميل: نجح")
        
        results.append("عمليات العملاء: ✅ تعمل بشكل صحيح")
    except Exception as e:
        print(f"❌ خطأ في عمليات العملاء: {e}")
        results.append("عمليات العملاء: ❌ خطأ")
    
    # 5. اختبار هيكل الملفات
    print("\n📁 اختبار هيكل الملفات...")
    required_files = [
        "src/__init__.py",
        "src/main.py", 
        "src/ui.py",
        "src/db.py",
        "requirements.txt",
        "README.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if not missing_files:
        print("✅ جميع الملفات المطلوبة موجودة")
        results.append("هيكل الملفات: ✅ مكتمل")
    else:
        print(f"❌ ملفات مفقودة: {missing_files}")
        results.append("هيكل الملفات: ❌ ناقص")
    
    # النتيجة النهائية
    print("\n" + "=" * 60)
    print("📋 تقرير الاختبار النهائي")
    print("=" * 60)
    
    success_count = sum(1 for result in results if "✅" in result)
    total_count = len(results)
    success_rate = (success_count / total_count * 100) if total_count > 0 else 0
    
    for result in results:
        print(f"  {result}")
    
    print(f"\n📊 النتيجة: {success_count}/{total_count} ({success_rate:.1f}%)")
    
    if success_rate >= 90:
        print("🎉 النظام جاهز للتسليم!")
        status = "جاهز للتسليم"
    elif success_rate >= 75:
        print("⚠️ النظام يحتاج تحسينات طفيفة")
        status = "يحتاج تحسينات طفيفة"
    else:
        print("🚨 النظام يحتاج إصلاحات مهمة")
        status = "يحتاج إصلاحات"
    
    # حفظ التقرير
    with open("final_test_report.txt", "w", encoding="utf-8") as f:
        f.write("تقرير الاختبار النهائي - نظام نقاط البيع\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"تاريخ الاختبار: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for result in results:
            f.write(f"{result}\n")
        
        f.write(f"\nالنتيجة النهائية: {success_count}/{total_count} ({success_rate:.1f}%)\n")
        f.write(f"الحالة: {status}\n")
        
        f.write("\nالمكونات المختبرة:\n")
        f.write("- قاعدة البيانات ووظائفها\n")
        f.write("- واجهة المستخدم ومكوناتها\n")
        f.write("- عمليات المنتجات (إضافة، حذف، بحث)\n")
        f.write("- عمليات العملاء (إضافة، حذف)\n")
        f.write("- هيكل الملفات والمتطلبات\n")
        
        f.write(f"\nعدد المنتجات في النظام: {len(db.get_all_products())}\n")
        f.write(f"عدد العملاء في النظام: {len(db.get_all_customers())}\n")
        f.write(f"عدد الفواتير في النظام: {len(db.get_all_invoices())}\n")
    
    print(f"\n💾 تم حفظ التقرير في: final_test_report.txt")
    
    return success_rate >= 90

if __name__ == "__main__":
    try:
        ready = test_complete_system()
        exit(0 if ready else 1)
    except Exception as e:
        print(f"\n🚨 خطأ في تشغيل الاختبار: {e}")
        exit(1)
