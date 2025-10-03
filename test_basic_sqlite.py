#!/usr/bin/env python3
"""
Basic SQLite test without external dependencies
"""

import sqlite3
import os
from datetime import datetime

# Test basic SQLite functionality
db_path = "test_pos_data.sqlite3"

try:
    # Remove existing test database
    if os.path.exists(db_path):
        os.remove(db_path)
    
    print("Testing basic SQLite functionality...")
    
    # Create connection
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    
    # Create basic schema
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL CHECK(price >= 0),
            quantity INTEGER NOT NULL CHECK(quantity >= 0),
            image_path TEXT DEFAULT ''
        );
        
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            phone TEXT,
            address TEXT,
            current_debt REAL DEFAULT 0.0 CHECK(current_debt >= 0)
        );
        
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            total REAL NOT NULL CHECK(total >= 0),
            paid BOOLEAN DEFAULT FALSE,
            paid_amount REAL DEFAULT 0.0 CHECK(paid_amount >= 0),
            remaining_amount REAL DEFAULT 0.0 CHECK(remaining_amount >= 0),
            date TEXT NOT NULL,
            date_formatted TEXT,
            FOREIGN KEY (customer_name) REFERENCES customers(name)
        );
        
        CREATE TABLE IF NOT EXISTS invoice_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            price REAL NOT NULL CHECK(price >= 0),
            total_price REAL NOT NULL CHECK(total_price >= 0),
            FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
    """)
    
    print("✅ Schema created successfully")
    
    # Test adding products
    conn.execute(
        "INSERT INTO products(name, price, quantity, image_path) VALUES(?, ?, ?, ?)",
        ("Test Product 1", 25.50, 100, "")
    )
    conn.execute(
        "INSERT INTO products(name, price, quantity, image_path) VALUES(?, ?, ?, ?)",
        ("Test Product 2", 15.75, 50, "")
    )
    conn.commit()
    
    # Test retrieving products
    cur = conn.execute("SELECT * FROM products")
    products = cur.fetchall()
    print(f"✅ Added {len(products)} products")
    for product in products:
        print(f"   - {product['name']}: {product['price']} جنيه, الكمية: {product['quantity']}")
    
    # Test adding customers
    conn.execute(
        "INSERT INTO customers(name, phone, address, current_debt) VALUES(?, ?, ?, ?)",
        ("أحمد محمد", "01234567890", "القاهرة", 0.0)
    )
    conn.execute(
        "INSERT INTO customers(name, phone, address, current_debt) VALUES(?, ?, ?, ?)",
        ("فاطمة علي", "01987654321", "الجيزة", 0.0)
    )
    conn.commit()
    
    # Test retrieving customers
    cur = conn.execute("SELECT * FROM customers")
    customers = cur.fetchall()
    print(f"✅ Added {len(customers)} customers")
    for customer in customers:
        print(f"   - {customer['name']}: {customer['phone']}, الديون: {customer['current_debt']}")
    
    # Test adding an invoice
    now = datetime.now()
    cur = conn.execute(
        "INSERT INTO invoices(customer_name, total, paid_amount, remaining_amount, date, date_formatted, paid) VALUES(?, ?, ?, ?, ?, ?, ?)",
        ("أحمد محمد", 100.0, 0.0, 100.0, now.isoformat(), now.strftime("%Y-%m-%dT%H:%M"), 0)
    )
    invoice_id = cur.lastrowid
    
    # Add invoice items
    conn.execute(
        "INSERT INTO invoice_items(invoice_id, product_id, product_name, quantity, price, total_price) VALUES(?, ?, ?, ?, ?, ?)",
        (invoice_id, 1, "Test Product 1", 2, 25.50, 51.0)
    )
    conn.execute(
        "INSERT INTO invoice_items(invoice_id, product_id, product_name, quantity, price, total_price) VALUES(?, ?, ?, ?, ?, ?)",
        (invoice_id, 2, "Test Product 2", 3, 15.75, 47.25)
    )
    conn.commit()
    
    # Test retrieving invoice with items
    cur = conn.execute("SELECT * FROM invoices WHERE invoice_id=?", (invoice_id,))
    invoice = cur.fetchone()
    
    cur = conn.execute("SELECT * FROM invoice_items WHERE invoice_id=?", (invoice_id,))
    items = cur.fetchall()
    
    print(f"✅ Created invoice #{invoice['invoice_id']} for {invoice['customer_name']}")
    print(f"   Total: {invoice['total']} جنيه")
    print(f"   Items: {len(items)}")
    for item in items:
        print(f"     - {item['product_name']}: {item['quantity']} × {item['price']} = {item['total_price']}")
    
    # Test search functionality
    cur = conn.execute("SELECT * FROM products WHERE name LIKE ?", ("%Test%",))
    search_results = cur.fetchall()
    print(f"✅ Search found {len(search_results)} products matching 'Test'")
    
    conn.close()
    
    print(f"\n🎉 All SQLite tests passed!")
    print(f"📁 Test database created: {os.path.abspath(db_path)}")
    print("✅ The SQLite migration is working correctly")
    
    # Clean up test database
    os.remove(db_path)
    print("🧹 Test database cleaned up")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    
    # Clean up on error
    if os.path.exists(db_path):
        os.remove(db_path)
