#!/usr/bin/env python3
"""
سكريبت حذف جميع المنتجات من قاعدة البيانات
"""

from src import db

def clear_all_products():
    """حذف جميع المنتجات"""
    try:
        db.init_db()
        products = db.get_products()
        
        if not products:
            print("❌ لا توجد منتجات في قاعدة البيانات")
            return
        
        print(f"📦 تم العثور على {len(products)} منتج")
        
        # حذف جميع المنتجات
        deleted_count = 0
        for product in products:
            if db.delete_product(product['product_id']):
                deleted_count += 1
                print(f"✅ تم حذف: {product.get('name', 'غير محدد')}")
        
        print(f"\n🎉 تم الانتهاء!")
        print(f"تم حذف {deleted_count} من أصل {len(products)} منتج")
        
    except Exception as e:
        print(f"❌ خطأ: {e}")

if __name__ == "__main__":
    print("=== حذف جميع المنتجات ===")
    confirm = "نعم"  # تأكيد تلقائي
    
    if True:  # تأكيد تلقائي
        clear_all_products()
    else:
        print("❌ تم إلغاء العملية")
