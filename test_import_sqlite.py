#!/usr/bin/env python3
"""
Test import functionality with SQLite
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("Testing import functionality with SQLite...")
    
    # Initialize database
    if db.init_db():
        print("✅ Database initialized")
    else:
        print("❌ Failed to initialize database")
        sys.exit(1)
    
    # Test the functions used by import_products.py
    print("\n📦 Testing product import functions...")
    
    # Test add_product (used by import script)
    result = db.add_product("فلتر زيت", 25.50, 100, "")
    if result:
        print("✅ add_product() works")
    else:
        print("❌ add_product() failed")
    
    result = db.add_product("شمعة إشعال", 15.00, 200, "")
    if result:
        print("✅ Second product added")
    
    # Test get_products (used by UI)
    products = db.get_products()
    print(f"✅ Found {len(products)} products in database")
    
    for product in products:
        print(f"   - {product.get('name', 'Unknown')}: {product.get('price', 0)} جنيه")
    
    # Test search_products (used by UI)
    search_results = db.search_products("فلتر")
    print(f"✅ Search for 'فلتر' found {len(search_results)} products")
    
    # Test the exact pattern used by import_products.py
    print("\n🔄 Testing import pattern...")
    
    # Simulate what import_products.py does
    test_products = [
        {
            'name': 'إطار سيارة',
            'price': 450.00,
            'quantity': 50,
            'description': 'إطار مقاس 185/65R15',
            'image_path': ''
        },
        {
            'name': 'زيت محرك',
            'price': 85.00,
            'quantity': 30,
            'description': 'زيت محرك 5W-30',
            'image_path': ''
        }
    ]
    
    success_count = 0
    for product in test_products:
        try:
            result = db.add_product(
                name=product['name'],
                price=product['price'],
                quantity=product['quantity'],
                image_path=product['image_path']
            )
            
            if result:
                success_count += 1
                print(f"✅ Added: {product['name']}")
            else:
                print(f"❌ Failed to add: {product['name']}")
                
        except Exception as e:
            print(f"❌ Error adding {product['name']}: {e}")
    
    print(f"\n📊 Import simulation results:")
    print(f"   Successfully imported: {success_count}/{len(test_products)} products")
    
    # Final verification
    all_products = db.get_products()
    print(f"   Total products in database: {len(all_products)}")
    
    if success_count == len(test_products):
        print("\n🎉 Import functionality test PASSED!")
        print("✅ The import_products.py script will work with SQLite")
    else:
        print("\n❌ Import functionality test FAILED!")
    
    # Show database file location
    print(f"\n📁 SQLite database file: {db._DB_PATH}")
    if os.path.exists(db._DB_PATH):
        size = os.path.getsize(db._DB_PATH)
        print(f"   File size: {size} bytes")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Note: This test requires bcrypt to be installed")
    print("Run: pip install bcrypt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
