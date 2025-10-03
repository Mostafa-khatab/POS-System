#!/usr/bin/env python3
"""
سكريبت اختبار شامل لنظام نقاط البيع
يختبر جميع وظائف البرنامج قبل التسليم للعميل
"""

import sys
import os
from pathlib import Path
import time
import traceback

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src import db
from src.db import *

class SystemTester:
    def __init__(self):
        self.test_results = []
        self.passed_tests = 0
        self.failed_tests = 0
        
    def log_test(self, test_name, success, message=""):
        """تسجيل نتيجة الاختبار"""
        status = "✅ نجح" if success else "❌ فشل"
        result = f"{status} - {test_name}"
        if message:
            result += f" - {message}"
        
        self.test_results.append(result)
        print(result)
        
        if success:
            self.passed_tests += 1
        else:
            self.failed_tests += 1
    
    def test_database_connection(self):
        """اختبار الاتصال بقاعدة البيانات"""
        print("\n🔍 اختبار قاعدة البيانات...")
        
        try:
            # اختبار تهيئة قاعدة البيانات
            result = init_db()
            self.log_test("تهيئة قاعدة البيانات", result)
            
            # اختبار الحصول على قاعدة البيانات
            database = get_db()
            self.log_test("الاتصال بقاعدة البيانات", database is not None)
            
            # اختبار المجموعات
            collections = database.list_collection_names()
            expected_collections = ["products", "customers", "invoices", "admin", "counters"]
            
            for collection in expected_collections:
                exists = collection in collections
                self.log_test(f"مجموعة {collection}", exists)
            
        except Exception as e:
            self.log_test("اتصال قاعدة البيانات", False, str(e))
    
    def test_product_operations(self):
        """اختبار عمليات المنتجات"""
        print("\n🛍️ اختبار عمليات المنتجات...")
        
        try:
            # إضافة منتج تجريبي
            test_product_id = add_product("منتج تجريبي", 100.0, 10, "")
            self.log_test("إضافة منتج", test_product_id > 0)
            
            if test_product_id > 0:
                # البحث عن المنتج
                products = search_products("منتج تجريبي")
                self.log_test("البحث عن منتج", len(products) > 0)
                
                # تحديث المنتج
                update_result = update_product(test_product_id, "منتج تجريبي محدث", 120.0, 15, "")
                self.log_test("تحديث منتج", update_result)
                
                # الحصول على جميع المنتجات
                all_products = get_all_products()
                self.log_test("الحصول على جميع المنتجات", len(all_products) > 0)
                
                # حذف المنتج التجريبي
                delete_result = delete_product(test_product_id)
                self.log_test("حذف منتج", delete_result)
            
        except Exception as e:
            self.log_test("عمليات المنتجات", False, str(e))
    
    def test_customer_operations(self):
        """اختبار عمليات العملاء"""
        print("\n👤 اختبار عمليات العملاء...")
        
        try:
            # إضافة عميل تجريبي
            test_customer_id = add_customer("عميل تجريبي", "01234567890", "عنوان تجريبي")
            self.log_test("إضافة عميل", test_customer_id > 0)
            
            if test_customer_id > 0:
                # البحث عن العميل
                customers = search_customers("عميل تجريبي")
                self.log_test("البحث عن عميل", len(customers) > 0)
                
                # تحديث العميل
                update_result = update_customer(test_customer_id, "عميل تجريبي محدث", "01987654321", "عنوان محدث")
                self.log_test("تحديث عميل", update_result)
                
                # الحصول على جميع العملاء
                all_customers = get_all_customers()
                self.log_test("الحصول على جميع العملاء", len(all_customers) >= 0)
                
                # حذف العميل التجريبي
                delete_result = delete_customer(test_customer_id)
                self.log_test("حذف عميل", delete_result)
            
        except Exception as e:
            self.log_test("عمليات العملاء", False, str(e))
    
    def test_invoice_operations(self):
        """اختبار عمليات الفواتير"""
        print("\n🧾 اختبار عمليات الفواتير...")
        
        try:
            # إنشاء منتج وعميل للاختبار
            product_id = add_product("منتج للفاتورة", 50.0, 20, "")
            customer_id = add_customer("عميل للفاتورة", "01111111111", "عنوان للاختبار")
            
            if product_id > 0 and customer_id > 0:
                # إنشاء فاتورة تجريبية
                invoice_items = [{"product_id": product_id, "quantity": 2, "price": 50.0}]
                invoice_id = create_invoice(customer_id, invoice_items, 100.0, 0.0, 100.0)
                self.log_test("إنشاء فاتورة", invoice_id > 0)
                
                if invoice_id > 0:
                    # البحث عن الفاتورة
                    invoices = search_invoices_by_customer(customer_id)
                    self.log_test("البحث عن فاتورة", len(invoices) > 0)
                    
                    # الحصول على جميع الفواتير
                    all_invoices = get_all_invoices()
                    self.log_test("الحصول على جميع الفواتير", len(all_invoices) > 0)
                
                # تنظيف البيانات التجريبية
                delete_product(product_id)
                delete_customer(customer_id)
            
        except Exception as e:
            self.log_test("عمليات الفواتير", False, str(e))
    
    def test_data_integrity(self):
        """اختبار سلامة البيانات"""
        print("\n🔒 اختبار سلامة البيانات...")
        
        try:
            # اختبار العدادات
            counters_db = get_db()["counters"]
            
            product_counter = counters_db.find_one({"name": "product_id"})
            self.log_test("عداد المنتجات", product_counter is not None)
            
            customer_counter = counters_db.find_one({"name": "customer_id"})
            self.log_test("عداد العملاء", customer_counter is not None)
            
            invoice_counter = counters_db.find_one({"name": "invoice_id"})
            self.log_test("عداد الفواتير", invoice_counter is not None)
            
            # اختبار المدير الافتراضي
            admin_db = get_db()["admin"]
            admin_user = admin_db.find_one({"username": "admin"})
            self.log_test("حساب المدير الافتراضي", admin_user is not None)
            
        except Exception as e:
            self.log_test("سلامة البيانات", False, str(e))
    
    def test_imported_products(self):
        """اختبار المنتجات المستوردة"""
        print("\n📦 اختبار المنتجات المستوردة...")
        
        try:
            products = get_all_products()
            self.log_test("وجود منتجات مستوردة", len(products) > 0, f"عدد المنتجات: {len(products)}")
            
            if len(products) > 0:
                # اختبار عينة من المنتجات
                sample_products = products[:5]
                
                for product in sample_products:
                    # التحقق من وجود البيانات المطلوبة
                    has_name = 'name' in product and product['name']
                    has_price = 'price' in product and product['price'] > 0
                    has_quantity = 'quantity' in product and product['quantity'] >= 0
                    
                    product_valid = has_name and has_price and has_quantity
                    self.log_test(f"صحة بيانات منتج: {product.get('name', 'غير معروف')}", product_valid)
            
        except Exception as e:
            self.log_test("المنتجات المستوردة", False, str(e))
    
    def test_ui_components(self):
        """اختبار مكونات واجهة المستخدم"""
        print("\n🖥️ اختبار مكونات الواجهة...")
        
        try:
            # اختبار استيراد الوحدات
            from src.ui import DashboardPage, ProductsPage, CustomersPage, InvoicesPage
            self.log_test("استيراد صفحة لوحة التحكم", True)
            self.log_test("استيراد صفحة المنتجات", True)
            self.log_test("استيراد صفحة العملاء", True)
            self.log_test("استيراد صفحة الفواتير", True)
            
            # اختبار استيراد الوحدة الرئيسية
            from src.main import MainWindow
            self.log_test("استيراد النافذة الرئيسية", True)
            
        except Exception as e:
            self.log_test("مكونات الواجهة", False, str(e))
    
    def test_file_structure(self):
        """اختبار هيكل الملفات"""
        print("\n📁 اختبار هيكل الملفات...")
        
        required_files = [
            "src/__init__.py",
            "src/main.py", 
            "src/ui.py",
            "src/db.py",
            "requirements.txt",
            "README.md"
        ]
        
        for file_path in required_files:
            exists = os.path.exists(file_path)
            self.log_test(f"ملف {file_path}", exists)
    
    def run_all_tests(self):
        """تشغيل جميع الاختبارات"""
        print("🚀 بدء اختبار النظام الشامل...")
        print("=" * 60)
        
        start_time = time.time()
        
        # تشغيل الاختبارات
        self.test_file_structure()
        self.test_database_connection()
        self.test_data_integrity()
        self.test_imported_products()
        self.test_product_operations()
        self.test_customer_operations()
        self.test_invoice_operations()
        self.test_ui_components()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # تقرير النتائج
        print("\n" + "=" * 60)
        print("📊 تقرير نتائج الاختبار")
        print("=" * 60)
        
        total_tests = self.passed_tests + self.failed_tests
        success_rate = (self.passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"⏱️  مدة الاختبار: {duration:.2f} ثانية")
        print(f"📈 إجمالي الاختبارات: {total_tests}")
        print(f"✅ الاختبارات الناجحة: {self.passed_tests}")
        print(f"❌ الاختبارات الفاشلة: {self.failed_tests}")
        print(f"📊 معدل النجاح: {success_rate:.1f}%")
        
        if self.failed_tests > 0:
            print("\n⚠️  الاختبارات الفاشلة:")
            for result in self.test_results:
                if "❌ فشل" in result:
                    print(f"   {result}")
        
        print("\n" + "=" * 60)
        
        if success_rate >= 90:
            print("🎉 النظام جاهز للتسليم! معدل النجاح ممتاز")
        elif success_rate >= 75:
            print("⚠️  النظام يحتاج تحسينات طفيفة قبل التسليم")
        else:
            print("🚨 النظام يحتاج إصلاحات مهمة قبل التسليم")
        
        return success_rate >= 90

def main():
    """الدالة الرئيسية"""
    tester = SystemTester()
    
    try:
        # تهيئة قاعدة البيانات
        init_db()
        
        # تشغيل الاختبارات
        ready_for_delivery = tester.run_all_tests()
        
        # حفظ التقرير
        with open("test_report.txt", "w", encoding="utf-8") as f:
            f.write("تقرير اختبار نظام نقاط البيع\n")
            f.write("=" * 40 + "\n\n")
            
            for result in tester.test_results:
                f.write(result + "\n")
            
            f.write(f"\nإجمالي الاختبارات: {tester.passed_tests + tester.failed_tests}\n")
            f.write(f"الناجحة: {tester.passed_tests}\n")
            f.write(f"الفاشلة: {tester.failed_tests}\n")
            f.write(f"معدل النجاح: {(tester.passed_tests / (tester.passed_tests + tester.failed_tests) * 100):.1f}%\n")
        
        print(f"\n💾 تم حفظ التقرير في: test_report.txt")
        
        return 0 if ready_for_delivery else 1
        
    except Exception as e:
        print(f"\n🚨 خطأ في تشغيل الاختبارات: {e}")
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit(main())
