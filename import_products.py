#!/usr/bin/env python3
"""
سكريبت استيراد المنتجات من ملف PDF
يقرأ المنتجات من ملف product.pdf ويضيفها إلى قاعدة البيانات مع زيادة السعر 25%
"""

import os
import sys
import re
from typing import List, Dict, Any
import PyPDF2
import pdfplumber
from src import db

def extract_text_from_pdf(pdf_path: str) -> str:
    """استخراج النص من ملف PDF."""
    try:
        text = ""
        
        # محاولة استخدام pdfplumber أولاً (أفضل للعربية)
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            print(f"تم استخراج النص باستخدام pdfplumber")
            return text
        except Exception as e:
            print(f"فشل pdfplumber: {e}")
        
        # محاولة استخدام PyPDF2 كبديل
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            print(f"تم استخراج النص باستخدام PyPDF2")
            return text
        except Exception as e:
            print(f"فشل PyPDF2: {e}")
        
        return ""
        
    except Exception as e:
        print(f"خطأ في استخراج النص من PDF: {e}")
        return ""

def parse_products_from_text(text: str) -> List[Dict[str, Any]]:
    """تحليل النص واستخراج معلومات المنتجات."""
    products = []
    
    # تقسيم النص إلى أسطر
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # البحث عن نمط: صافي السعر | سعر الوحدة | الكمية | اسم_المنتج | الكود | رقم_السطر
        # مثال: 540.00 10 54 رشرشم حوتفم لمارف ليت 01588 1
        pattern = r'^(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\s+(\d+)\s+(.+?)\s+(\d+)\s+(\d+)$'
        match = re.search(pattern, line)
        
        if match:
            try:
                total_price = float(match.group(1))  # صافي السعر (الصنف)
                unit_price = float(match.group(2))  # سعر الوحدة
                quantity = int(match.group(3))  # الكمية
                name_raw = match.group(4).strip()  # اسم المنتج
                code = match.group(5)  # الكود
                line_num = match.group(6)  # رقم السطر
                
                # تنظيف اسم المنتج (إزالة الأرقام والرموز)
                name_clean = re.sub(r'[^\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\s]', '', name_raw).strip()
                
                if name_clean and len(name_clean) > 2:
                    # عكس النص العربي ليصبح صحيحاً
                    name = reverse_arabic_text(name_clean)
                    
                    # زيادة سعر الوحدة 25%
                    new_unit_price = unit_price * 1.25
                    
                    # حساب صافي السعر الجديد (سعر الوحدة × الكمية)
                    new_total_price = new_unit_price * quantity
                    
                    products.append({
                        'name': name,
                        'price': new_unit_price,  # سعر الوحدة
                        'quantity': quantity,  # الكمية
                        'description': f'مستورد من PDF - سعر الوحدة الأصلي: {unit_price:.2f} - صافي السعر الأصلي: {total_price:.2f} - الكود: {code}',
                        'image_path': ''
                    })
                    print(f"تم العثور على منتج: {name} - سعر الوحدة الجديد: {new_unit_price:.2f} - الكمية: {quantity} - صافي السعر: {new_total_price:.2f}")
                    
            except (ValueError, IndexError) as e:
                continue
        else:
            # محاولة نمط بديل: صافي السعر | سعر الوحدة | الكمية | اسم_المنتج
            # مثال: 30.00 1 30 ىتيص عراك دلج
            pattern2 = r'^(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\s+(\d+)\s+(.+?)$'
            match2 = re.search(pattern2, line)
            
            if match2:
                try:
                    total_price = float(match2.group(1))  # صافي السعر
                    unit_price = float(match2.group(2))  # سعر الوحدة
                    quantity = int(match2.group(3))  # الكمية
                    name_raw = match2.group(4).strip()  # اسم المنتج
                    
                    # تنظيف اسم المنتج
                    name_clean = re.sub(r'[^\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\s]', '', name_raw).strip()
                    
                    if name_clean and len(name_clean) > 2:
                        name = reverse_arabic_text(name_clean)
                        
                        # زيادة سعر الوحدة 25%
                        new_unit_price = unit_price * 1.25
                        
                        # حساب صافي السعر الجديد
                        new_total_price = new_unit_price * quantity
                        
                        products.append({
                            'name': name,
                            'price': new_unit_price,  # سعر الوحدة
                            'quantity': quantity,  # الكمية
                            'description': f'مستورد من PDF - سعر الوحدة الأصلي: {unit_price:.2f} - صافي السعر الأصلي: {total_price:.2f}',
                            'image_path': ''
                        })
                        print(f"تم العثور على منتج: {name} - سعر الوحدة الجديد: {new_unit_price:.2f} - الكمية: {quantity} - صافي السعر: {new_total_price:.2f}")
                        
                except (ValueError, IndexError) as e:
                    continue
            else:
                # محاولة نمط ثالث: صافي السعر | سعر الوحدة | الكمية | اسم_المنتج | الكود
                # مثال: 540.00 10 54 رشرشم حوتفم لمارف ليت 01588
                pattern3 = r'^(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\s+(\d+)\s+(.+?)\s+(\d+)$'
                match3 = re.search(pattern3, line)
                
                if match3:
                    try:
                        total_price = float(match3.group(1))  # صافي السعر
                        unit_price = float(match3.group(2))  # سعر الوحدة
                        quantity = int(match3.group(3))  # الكمية
                        name_raw = match3.group(4).strip()  # اسم المنتج
                        code = match3.group(5)  # الكود
                        
                        # تنظيف اسم المنتج
                        name_clean = re.sub(r'[^\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\s]', '', name_raw).strip()
                        
                        if name_clean and len(name_clean) > 2:
                            name = reverse_arabic_text(name_clean)
                            
                            # زيادة سعر الوحدة 25%
                            new_unit_price = unit_price * 1.25
                            
                            # حساب صافي السعر الجديد
                            new_total_price = new_unit_price * quantity
                            
                            products.append({
                                'name': name,
                                'price': new_unit_price,  # سعر الوحدة
                                'quantity': quantity,  # الكمية
                                'description': f'مستورد من PDF - سعر الوحدة الأصلي: {unit_price:.2f} - صافي السعر الأصلي: {total_price:.2f} - الكود: {code}',
                                'image_path': ''
                            })
                            print(f"تم العثور على منتج: {name} - سعر الوحدة الجديد: {new_unit_price:.2f} - الكمية: {quantity} - صافي السعر: {new_total_price:.2f}")
                            
                    except (ValueError, IndexError) as e:
                        continue
    
    return products

def reverse_arabic_text(text: str) -> str:
    """عكس النص العربي ليصبح صحيحاً"""
    # تقسيم النص إلى كلمات
    words = text.split()
    
    # عكس ترتيب الكلمات
    reversed_words = []
    for word in words:
        # عكس ترتيب الأحرف في كل كلمة
        reversed_word = word[::-1]
        reversed_words.append(reversed_word)
    
    # عكس ترتيب الكلمات
    return ' '.join(reversed_words[::-1])

def manual_extract_products(text: str) -> List[Dict[str, Any]]:
    """استخراج يدوي للمنتجات من النص."""
    products = []
    
    # البحث عن الأرقام في النص
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # البحث عن أرقام في السطر
        numbers = re.findall(r'\d+(?:\.\d+)?', line)
        if len(numbers) >= 2:
            try:
                # افتراض أن الرقم الأول هو السعر والثاني هو الكمية
                price = float(numbers[0])
                quantity = int(float(numbers[1]))
                
                # استخراج اسم المنتج (النص قبل الأرقام)
                name_part = re.split(r'\d', line)[0].strip()
                if name_part and len(name_part) > 2:
                    # زيادة السعر 25%
                    new_price = price * 1.25
                    
                    products.append({
                        'name': name_part,
                        'price': new_price,
                        'quantity': quantity,
                        'description': f'مستورد من PDF - السعر الأصلي: {price}',
                        'image_path': ''
                    })
                    print(f"تم العثور على منتج يدوياً: {name_part} - السعر الجديد: {new_price:.2f} - الكمية: {quantity}")
                    
            except (ValueError, IndexError):
                continue
    
    return products

def import_products_to_database(products: List[Dict[str, Any]]) -> int:
    """استيراد المنتجات إلى قاعدة البيانات."""
    success_count = 0
    
    for product in products:
        try:
            result = db.add_product(
                name=product['name'],
                price=product['price'],
                quantity=product['quantity'],
                image_path=product['image_path']
            )
            
            if result:
                success_count += 1
                print(f"✅ تم إضافة المنتج: {product['name']}")
            else:
                print(f"❌ فشل في إضافة المنتج: {product['name']}")
                
        except Exception as e:
            print(f"❌ خطأ في إضافة المنتج {product['name']}: {e}")
    
    return success_count

def main():
    """الدالة الرئيسية."""
    print("=== سكريبت استيراد المنتجات من PDF ===")
    print("معرض الأخوة - 01023401887")
    print("=" * 40)
    
    # البحث عن ملف PDF
    pdf_files = []
    for file in os.listdir('.'):
        if file.lower().endswith('.pdf') and 'product' in file.lower():
            pdf_files.append(file)
    
    if not pdf_files:
        print("❌ لم يتم العثور على ملف product.pdf في المجلد الحالي")
        print("تأكد من وجود الملف في نفس مجلد السكريبت")
        return
    
    pdf_file = pdf_files[0]
    print(f"📄 تم العثور على الملف: {pdf_file}")
    
    # استخراج النص
    print("🔄 جاري استخراج النص من PDF...")
    text = extract_text_from_pdf(pdf_file)
    
    if not text:
        print("❌ فشل في استخراج النص من PDF")
        return
    
    print(f"✅ تم استخراج {len(text)} حرف من PDF")
    
    # تحليل المنتجات
    print("🔄 جاري تحليل المنتجات...")
    products = parse_products_from_text(text)
    
    if not products:
        print("❌ لم يتم العثور على منتجات في الملف")
        print("تأكد من أن الملف يحتوي على معلومات المنتجات بصيغة واضحة")
        return
    
    print(f"✅ تم العثور على {len(products)} منتج")
    
    # عرض المنتجات
    print("\n📋 المنتجات المستخرجة:")
    print("-" * 60)
    for i, product in enumerate(products, 1):
        print(f"{i}. {product['name']} - {product['price']:.2f} جنيه - {product['quantity']} قطعة")
    
    # تأكيد الاستيراد
    print(f"\n❓ هل تريد استيراد {len(products)} منتج إلى قاعدة البيانات؟")
    confirm = input("اكتب 'نعم' للمتابعة: ").strip()
    
    if confirm.lower() in ['نعم', 'yes', 'y', 'ن']:
        # تهيئة قاعدة البيانات
        print("🔄 جاري تهيئة قاعدة البيانات...")
        db.init_db()
        
        # استيراد المنتجات
        print("🔄 جاري استيراد المنتجات...")
        success_count = import_products_to_database(products)
        
        print(f"\n✅ تم الانتهاء!")
        print(f"تم استيراد {success_count} من أصل {len(products)} منتج بنجاح")
        
        if success_count < len(products):
            print("⚠️  بعض المنتجات لم يتم استيرادها، تحقق من رسائل الخطأ أعلاه")
    else:
        print("❌ تم إلغاء العملية")

if __name__ == "__main__":
    main()
