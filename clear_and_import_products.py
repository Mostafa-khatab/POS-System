#!/usr/bin/env python3
"""
Script to clear all products from database and import new ones from product.pdf
with 25% price markup
"""

import sys
import os
import re
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src import db as db_layer
import PyPDF2

def clear_all_products():
    """Clear all products from the database"""
    try:
        db = db_layer.get_db()
        products_collection = db["products"]
        
        # Count products before deletion
        count_before = products_collection.count_documents({})
        print(f"عدد المنتجات قبل الحذف: {count_before}")
        
        # Delete all products
        result = products_collection.delete_many({})
        print(f"تم حذف {result.deleted_count} منتج")
        
        # Reset product counter
        counters_collection = db["counters"]
        counters_collection.update_one(
            {"name": "product_id"},
            {"$set": {"value": 0}},
            upsert=True
        )
        print("تم إعادة تعيين عداد المنتجات")
        
        return True
    except Exception as e:
        print(f"خطأ في حذف المنتجات: {e}")
        return False

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"خطأ في قراءة ملف PDF: {e}")
        return None

def parse_products_from_text(text):
    """Parse product data from extracted text"""
    products = []
    
    # Split text into lines
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Try to find patterns like: Product Name - Price - Quantity
        # or Product Name Price Quantity
        # This is a basic pattern, you might need to adjust based on your PDF format
        
        # Pattern 1: Name - Price - Quantity
        pattern1 = r'(.+?)\s*-\s*(\d+(?:\.\d+)?)\s*-\s*(\d+)'
        match1 = re.search(pattern1, line)
        
        if match1:
            name = match1.group(1).strip()
            price = float(match1.group(2))
            quantity = int(match1.group(3))
            
            # Add 25% markup to price
            price_with_markup = price * 1.25
            
            products.append({
                'name': name,
                'price': round(price_with_markup, 2),
                'quantity': quantity
            })
            continue
        
        # Pattern 2: Name Price Quantity (space separated)
        pattern2 = r'(.+?)\s+(\d+(?:\.\d+)?)\s+(\d+)$'
        match2 = re.search(pattern2, line)
        
        if match2:
            name = match2.group(1).strip()
            price = float(match2.group(2))
            quantity = int(match2.group(3))
            
            # Add 25% markup to price
            price_with_markup = price * 1.25
            
            products.append({
                'name': name,
                'price': round(price_with_markup, 2),
                'quantity': quantity
            })
            continue
        
        # Pattern 3: Try to find any numbers that could be price and quantity
        numbers = re.findall(r'\d+(?:\.\d+)?', line)
        if len(numbers) >= 2 and len(line) > 10:  # At least 2 numbers and reasonable length
            # Assume last two numbers are price and quantity
            try:
                price = float(numbers[-2])
                quantity = int(float(numbers[-1]))
                
                # Remove numbers from line to get name
                name = line
                for num in numbers:
                    name = name.replace(num, '', 1)
                name = re.sub(r'\s+', ' ', name).strip()
                name = name.replace('-', '').strip()
                
                if name and len(name) > 2:  # Valid name
                    # Add 25% markup to price
                    price_with_markup = price * 1.25
                    
                    products.append({
                        'name': name,
                        'price': round(price_with_markup, 2),
                        'quantity': quantity
                    })
            except:
                continue
    
    return products

def add_products_to_database(products):
    """Add products to database"""
    added_count = 0
    
    for product in products:
        try:
            result = db_layer.add_product(
                name=product['name'],
                price=product['price'],
                quantity=product['quantity'],
                image_path=""
            )
            if result:
                added_count += 1
                print(f"تم إضافة: {product['name']} - السعر: {product['price']} - الكمية: {product['quantity']}")
            else:
                print(f"فشل في إضافة: {product['name']}")
        except Exception as e:
            print(f"خطأ في إضافة {product['name']}: {e}")
    
    return added_count

def main():
    """Main function"""
    print("🔄 بدء عملية تنظيف وإستيراد المنتجات...")
    
    # Initialize database
    db_layer.init_db()
    
    # Step 1: Clear all products
    print("\n📦 الخطوة 1: حذف جميع المنتجات الموجودة...")
    if not clear_all_products():
        print("❌ فشل في حذف المنتجات")
        return
    
    # Step 2: Check if PDF file exists
    pdf_path = "product.pdf"
    if not os.path.exists(pdf_path):
        print(f"❌ لم يتم العثور على ملف {pdf_path}")
        return
    
    # Step 3: Extract text from PDF
    print(f"\n📄 الخطوة 2: قراءة البيانات من {pdf_path}...")
    text = extract_text_from_pdf(pdf_path)
    if not text:
        print("❌ فشل في قراءة ملف PDF")
        return
    
    print(f"تم استخراج {len(text)} حرف من الملف")
    
    # Step 4: Parse products from text
    print("\n🔍 الخطوة 3: تحليل بيانات المنتجات...")
    products = parse_products_from_text(text)
    
    if not products:
        print("❌ لم يتم العثور على منتجات في الملف")
        print("نموذج من النص المستخرج:")
        print(text[:500] + "..." if len(text) > 500 else text)
        return
    
    print(f"تم العثور على {len(products)} منتج")
    
    # Show first few products for verification
    print("\nعينة من المنتجات المستخرجة:")
    for i, product in enumerate(products[:5]):
        print(f"{i+1}. {product['name']} - {product['price']} جنيه - {product['quantity']} قطعة")
    
    if len(products) > 5:
        print(f"... و {len(products) - 5} منتج آخر")
    
    # Step 5: Add products to database
    print(f"\n💾 الخطوة 4: إضافة {len(products)} منتج إلى قاعدة البيانات...")
    added_count = add_products_to_database(products)
    
    print(f"\n✅ تم الانتهاء! تم إضافة {added_count} من أصل {len(products)} منتج")
    
    if added_count < len(products):
        print(f"⚠️  فشل في إضافة {len(products) - added_count} منتج")

if __name__ == "__main__":
    main()
