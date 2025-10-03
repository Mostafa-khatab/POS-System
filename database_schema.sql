-- Database Schema for Spare Parts POS System
-- This file contains the database structure that will be created automatically

-- Products Table
-- Stores information about spare parts inventory
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL CHECK(price >= 0),
    quantity INTEGER NOT NULL CHECK(quantity >= 0),
    description TEXT,
    category TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Customers Table  
-- Stores customer information and debt tracking
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    phone TEXT,
    address TEXT,
    current_debt REAL DEFAULT 0.0 CHECK(current_debt >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Invoices Table
-- Stores invoice headers with payment status
CREATE TABLE IF NOT EXISTS invoices (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    total REAL NOT NULL CHECK(total >= 0),
    paid BOOLEAN DEFAULT FALSE,
    paid_amount REAL DEFAULT 0.0 CHECK(paid_amount >= 0),
    remaining_amount REAL DEFAULT 0.0 CHECK(remaining_amount >= 0),
    date TEXT NOT NULL,
    date_formatted TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_name) REFERENCES customers(name)
);

-- Invoice Items Table
-- Stores individual items within each invoice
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

-- Payments Table
-- Tracks partial payments made on invoices
CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL,
    amount REAL NOT NULL CHECK(amount > 0),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id) ON DELETE CASCADE
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);
CREATE INDEX IF NOT EXISTS idx_customers_name ON customers(name);
CREATE INDEX IF NOT EXISTS idx_invoices_customer ON invoices(customer_name);
CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(date);
CREATE INDEX IF NOT EXISTS idx_invoice_items_invoice ON invoice_items(invoice_id);
CREATE INDEX IF NOT EXISTS idx_payments_invoice ON payments(invoice_id);

-- Sample Data (Optional - remove in production)
-- INSERT INTO products (name, price, quantity, description, category) VALUES
-- ('فلتر زيت', 25.50, 100, 'فلتر زيت للسيارات', 'فلاتر'),
-- ('شمعة إشعال', 15.00, 200, 'شمعة إشعال عادية', 'كهرباء'),
-- ('إطار 185/65R15', 450.00, 50, 'إطار سيارة مقاس 185/65R15', 'إطارات');

-- INSERT INTO customers (name, phone, address) VALUES
-- ('أحمد محمد', '01234567890', 'القاهرة'),
-- ('فاطمة علي', '01987654321', 'الجيزة'),
-- ('محمود حسن', '01122334455', 'الإسكندرية');

-- Notes:
-- 1. This schema is automatically created when the application runs for the first time
-- 2. All tables include proper constraints and foreign key relationships
-- 3. Indexes are created for commonly queried columns
-- 4. The database uses SQLite format for portability
-- 5. Sample data is commented out - uncomment if needed for testing
