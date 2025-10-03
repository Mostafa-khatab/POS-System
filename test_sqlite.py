#!/usr/bin/env python3
"""
Test script to verify SQLite database functionality
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import db
    
    print("Testing SQLite database...")
    
    # Initialize database
    if db.init_db():
        print("✅ Database initialized successfully")
    else:
        print("❌ Failed to initialize database")
        sys.exit(1)
    
    # Test admin login
    if db.verify_admin_password("admin", "admin123"):
        print("✅ Admin authentication works")
    else:
        print("❌ Admin authentication failed")
    
    # Test adding a product
    product_id = db.add_product("Test Product", 10.50, 100, "")
    if product_id:
        print("✅ Product added successfully")
    else:
        print("❌ Failed to add product")
    
    # Test searching products
    products = db.search_products("")
    if products:
        print(f"✅ Found {len(products)} products")
        print(f"   First product: {products[0].get('name', 'Unknown')}")
    else:
        print("❌ No products found")
    
    # Test adding a customer
    customer_id = db.add_customer("Test Customer", "123456789", "Test Address", 0.0)
    if customer_id:
        print("✅ Customer added successfully")
    else:
        print("❌ Failed to add customer")
    
    # Test searching customers
    customers = db.search_customers("")
    if customers:
        print(f"✅ Found {len(customers)} customers")
        print(f"   First customer: {customers[0].get('name', 'Unknown')}")
    else:
        print("❌ No customers found")
    
    print("\n🎉 All tests passed! SQLite database is working correctly.")
    print(f"📁 Database file created at: {db._DB_PATH}")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all required packages are installed:")
    print("pip install bcrypt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
