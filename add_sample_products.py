#!/usr/bin/env python3
"""
إضافة منتجات تجريبية لقطع غيار السيارات
"""

import sys
import os

# إضافة مجلد src إلى المسار
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

import db as db_layer

def add_sample_products():
    """إضافة منتجات تجريبية لقطع غيار السيارات"""
    
    products = [
        # قطع غيار المحرك
        {"name": "فلتر هواء", "price": 150.0, "quantity": 25},
        {"name": "فلتر زيت", "price": 80.0, "quantity": 30},
        {"name": "فلتر بنزين", "price": 120.0, "quantity": 20},
        {"name": "شمعات احتراق", "price": 200.0, "quantity": 40},
        {"name": "سير مروحة", "price": 180.0, "quantity": 15},
        {"name": "طرمبة مياه", "price": 850.0, "quantity": 8},
        {"name": "ثرموستات", "price": 120.0, "quantity": 12},
        {"name": "حساس حرارة", "price": 250.0, "quantity": 10},
        
        # قطع غيار الفرامل
        {"name": "تيل فرامل أمامي", "price": 320.0, "quantity": 18},
        {"name": "تيل فرامل خلفي", "price": 280.0, "quantity": 15},
        {"name": "ديسك فرامل أمامي", "price": 450.0, "quantity": 12},
        {"name": "ديسك فرامل خلفي", "price": 380.0, "quantity": 10},
        {"name": "زيت فرامل", "price": 95.0, "quantity": 25},
        {"name": "خرطوم فرامل", "price": 150.0, "quantity": 20},
        
        # قطع غيار التعليق
        {"name": "مساعد أمامي", "price": 650.0, "quantity": 8},
        {"name": "مساعد خلفي", "price": 580.0, "quantity": 6},
        {"name": "سوستة أمامية", "price": 420.0, "quantity": 10},
        {"name": "سوستة خلفية", "price": 380.0, "quantity": 8},
        {"name": "مقص علوي", "price": 350.0, "quantity": 12},
        {"name": "مقص سفلي", "price": 320.0, "quantity": 10},
        {"name": "جلدة مقص", "price": 180.0, "quantity": 20},
        
        # الإطارات والعجل
        {"name": "إطار 185/65 R15", "price": 1200.0, "quantity": 16},
        {"name": "إطار 195/65 R15", "price": 1350.0, "quantity": 12},
        {"name": "إطار 205/55 R16", "price": 1500.0, "quantity": 10},
        {"name": "جنط حديد 15", "price": 450.0, "quantity": 8},
        {"name": "جنط ألومنيوم 16", "price": 850.0, "quantity": 6},
        {"name": "صمام هواء", "price": 25.0, "quantity": 50},
        
        # الكهرباء
        {"name": "بطارية 70 أمبير", "price": 1800.0, "quantity": 5},
        {"name": "بطارية 55 أمبير", "price": 1500.0, "quantity": 6},
        {"name": "دينامو", "price": 1200.0, "quantity": 4},
        {"name": "سلف", "price": 950.0, "quantity": 5},
        {"name": "لمبة H4", "price": 45.0, "quantity": 30},
        {"name": "لمبة H7", "price": 50.0, "quantity": 25},
        {"name": "فيوز 10 أمبير", "price": 15.0, "quantity": 100},
        {"name": "فيوز 15 أمبير", "price": 15.0, "quantity": 80},
        
        # الزيوت والسوائل
        {"name": "زيت محرك 20W50", "price": 280.0, "quantity": 20},
        {"name": "زيت محرك 10W40", "price": 320.0, "quantity": 18},
        {"name": "زيت فتيس عادي", "price": 180.0, "quantity": 15},
        {"name": "زيت فتيس أوتوماتيك", "price": 250.0, "quantity": 12},
        {"name": "سائل تبريد", "price": 120.0, "quantity": 25},
        {"name": "سائل غسيل زجاج", "price": 45.0, "quantity": 30},
        
        # قطع أخرى
        {"name": "مساحات زجاج أمامي", "price": 180.0, "quantity": 15},
        {"name": "مرآة جانبية", "price": 320.0, "quantity": 8},
        {"name": "كشاف ضباب", "price": 450.0, "quantity": 6},
        {"name": "إشارة جانبية", "price": 85.0, "quantity": 20},
        {"name": "مقبض باب", "price": 150.0, "quantity": 12},
        {"name": "ريموت مفاتيح", "price": 280.0, "quantity": 8},
    ]
    
    print(f"📦 بدء إضافة {len(products)} منتج...")
    
    success_count = 0
    failed_count = 0
    
    for product in products:
        try:
            result = db_layer.add_product(
                name=product["name"],
                price=product["price"],
                quantity=product["quantity"],
                image_path=""
            )
            
            if result:
                success_count += 1
                print(f"✅ تم إضافة: {product['name']}")
            else:
                failed_count += 1
                print(f"❌ فشل في إضافة: {product['name']}")
                
        except Exception as e:
            failed_count += 1
            print(f"❌ خطأ في إضافة {product['name']}: {e}")
    
    print(f"\n📊 النتائج:")
    print(f"✅ تم إضافة {success_count} منتج بنجاح")
    print(f"❌ فشل في إضافة {failed_count} منتج")
    print(f"📦 إجمالي المنتجات: {len(products)}")

def add_sample_customers():
    """إضافة عملاء تجريبيين"""
    
    customers = [
        {"name": "أحمد محمد", "phone": "01012345678", "address": "شارع النيل، المعادي، القاهرة"},
        {"name": "محمد علي", "phone": "01123456789", "address": "شارع الهرم، الجيزة"},
        {"name": "علي حسن", "phone": "01234567890", "address": "شارع الجمهورية، وسط البلد، القاهرة"},
        {"name": "حسن أحمد", "phone": "01098765432", "address": "شارع فيصل، الجيزة"},
        {"name": "محمود سعد", "phone": "01187654321", "address": "شارع مصر الجديدة، القاهرة"},
        {"name": "سعد محمود", "phone": "01276543210", "address": "شارع المقطم، القاهرة"},
        {"name": "خالد عبدالله", "phone": "01065432109", "address": "شارع الزمالك، القاهرة"},
        {"name": "عبدالله خالد", "phone": "01154321098", "address": "شارع المهندسين، الجيزة"},
    ]
    
    print(f"\n👥 بدء إضافة {len(customers)} عميل...")
    
    success_count = 0
    failed_count = 0
    
    for customer in customers:
        try:
            result = db_layer.add_customer(
                name=customer["name"],
                phone=customer["phone"],
                address=customer["address"],
                current_debt=0.0
            )
            
            if result:
                success_count += 1
                print(f"✅ تم إضافة العميل: {customer['name']}")
            else:
                failed_count += 1
                print(f"❌ فشل في إضافة العميل: {customer['name']}")
                
        except Exception as e:
            failed_count += 1
            print(f"❌ خطأ في إضافة العميل {customer['name']}: {e}")
    
    print(f"\n📊 نتائج العملاء:")
    print(f"✅ تم إضافة {success_count} عميل بنجاح")
    print(f"❌ فشل في إضافة {failed_count} عميل")

def main():
    print("=" * 60)
    print("🏪 إضافة بيانات تجريبية لمحل قطع غيار السيارات")
    print("=" * 60)
    
    # إضافة المنتجات
    add_sample_products()
    
    # إضافة العملاء
    add_sample_customers()
    
    print("\n🎉 تم الانتهاء من إضافة البيانات التجريبية!")
    print("يمكنك الآن تشغيل البرنامج واستكشاف الميزات.")

if __name__ == "__main__":
    main()
