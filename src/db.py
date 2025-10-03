import sqlite3
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, timedelta
import os
import json

# Try to import bcrypt, but make it optional
try:
    import bcrypt
    BCRYPT_AVAILABLE = True
except ImportError:
    BCRYPT_AVAILABLE = False
    print("⚠️  تحذير: bcrypt غير متوفر. سيتم استخدام تشفير بسيط (غير آمن للإنتاج)")
    print("   لتثبيت bcrypt: pip install bcrypt")

import sys

def get_db_path():
    """Get the correct path to the database file."""
    if getattr(sys, 'frozen', False):
        # Running as a bundled exe
        return os.path.join(os.path.dirname(sys.executable), "pos_data.sqlite3")
    else:
        # Running as a script
        return os.path.join(os.path.dirname(os.path.dirname(__file__)), "pos_data.sqlite3")

# SQLite connection
_DB_PATH = get_db_path()
_conn: Optional[sqlite3.Connection] = None

def _connect() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(_DB_PATH)
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA foreign_keys = ON;")
    return _conn

def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert sqlite3.Row to dict."""
    return {k: row[k] for k in row.keys()}

def get_db():
    """Get database instance."""
    return _connect()

def _exec_schema(conn: sqlite3.Connection):
    """Execute database schema from file or create minimal schema."""
    schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database_schema.sql")
    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
    except Exception:
        # Fallback minimal schema
        conn.executescript(
            """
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
            CREATE TABLE IF NOT EXISTS admin (
                username TEXT PRIMARY KEY,
                password BLOB NOT NULL
            );
            """
        )

def _ensure_columns(conn: sqlite3.Connection):
    """Ensure required columns exist."""
    # Check if image_path exists in products table
    cols = [r[1] for r in conn.execute("PRAGMA table_info(products);").fetchall()]
    if "image_path" not in cols:
        conn.execute("ALTER TABLE products ADD COLUMN image_path TEXT DEFAULT '';")

def init_db():
    """Initialize database with collections and default admin."""
    try:
        conn = _connect()
        _exec_schema(conn)
        _ensure_columns(conn)
        
        # Create default admin if not exists
        cur = conn.execute("SELECT 1 FROM admin WHERE username=?", ("admin",))
        if cur.fetchone() is None:
            if BCRYPT_AVAILABLE:
                hashed_password = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
            else:
                # Simple password storage (NOT SECURE - for testing only)
                hashed_password = "admin123".encode('utf-8')
            conn.execute("INSERT INTO admin(username, password) VALUES(?, ?)", ("admin", hashed_password))
        
        conn.commit()
        return True
    except Exception as e:
        return False

def get_next_id(collection_name: str) -> int:
    """Get next ID for a collection (SQLite uses AUTOINCREMENT)."""
    try:
        conn = _connect()
        table_map = {
            "product_id": "products",
            "customer_id": "customers", 
            "invoice_id": "invoices"
        }
        table = table_map.get(collection_name)
        if table:
            cur = conn.execute(f"SELECT COALESCE(MAX({collection_name}), 0) + 1 FROM {table}")
            return cur.fetchone()[0]
        return int(datetime.now().timestamp())
    except Exception:
        import time
        return int(time.time())

def verify_admin_password(username: str, password: str) -> bool:
    """Verify admin password."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT password FROM admin WHERE username=?", (username,))
        row = cur.fetchone()
        if not row:
            return False
        stored = row[0]
        
        # Handle both bcrypt and simple password formats
        if BCRYPT_AVAILABLE:
            try:
                # Try bcrypt verification
                if isinstance(stored, memoryview):
                    stored = stored.tobytes()
                return bcrypt.checkpw(password.encode('utf-8'), stored)
            except (ValueError, TypeError):
                # If bcrypt fails, try simple comparison
                pass
        
        # Simple password comparison (for testing without bcrypt)
        if isinstance(stored, bytes):
            stored = stored.decode('utf-8')
        elif isinstance(stored, memoryview):
            stored = stored.tobytes().decode('utf-8')
        return str(stored) == password
    except Exception:
        return False

def update_admin_password(username: str, new_password: str) -> bool:
    """Update admin password."""
    try:
        conn = _connect()
        if BCRYPT_AVAILABLE:
            hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        else:
            # Simple password storage (NOT SECURE - for testing only)
            hashed_password = new_password.encode('utf-8')
        cur = conn.execute("UPDATE admin SET password=? WHERE username=?", (hashed_password, username))
        conn.commit()
        return cur.rowcount > 0
    except Exception:
        return False

# Products
def add_product(name: str, price: float, quantity: int, image_path: str = "") -> int:
    """أdd a new product."""
    try:
        conn = _connect()
        
        # تحقق من عدم وجود منتج بنفس الاسم
        existing = conn.execute("SELECT product_id FROM products WHERE name = ?", (name,)).fetchone()
        if existing:
            print(f"خطأ: يوجد منتج باسم '{name}' بالفعل")
            return 0
            
        conn.execute(
            "INSERT INTO products(name, price, quantity, image_path) VALUES(?, ?, ?, ?)",
            (name, float(price), int(quantity), image_path or "")
        )
        conn.commit()
        return 1
    except Exception as e:
        print(f"خطأ في إضافة المنتج: {e}")
        return 0

def update_product(product_id: int, name: str, price: float, quantity: int, image_path: str = "") -> bool:
    """Update a product."""
    try:
        conn = _connect()
        cur = conn.execute(
            "UPDATE products SET name=?, price=?, quantity=?, image_path=? WHERE product_id=?",
            (name, float(price), int(quantity), image_path or "", int(product_id))
        )
        conn.commit()
        return cur.rowcount > 0
    except Exception:
        return False

def delete_product(product_id: int) -> bool:
    """Delete a product."""
    try:
        conn = _connect()
        cur = conn.execute("DELETE FROM products WHERE product_id=?", (int(product_id),))
        conn.commit()
        return cur.rowcount > 0
    except Exception:
        return False

def search_products(query: str) -> List[Dict[str, Any]]:
    """Search products by name or product_id."""
    try:
        conn = _connect()
        if not query or query.strip() == "":
            cur = conn.execute("SELECT * FROM products ORDER BY name")
            return [_row_to_dict(r) for r in cur.fetchall()]
        
        query = query.strip()
        results = []
        
        # Search by name (case-insensitive)
        cur = conn.execute(
            "SELECT * FROM products WHERE LOWER(name) LIKE LOWER(?) ORDER BY name", 
            (f"%{query}%",)
        )
        results.extend([_row_to_dict(r) for r in cur.fetchall()])
        
        # Search by product_id if query is numeric
        if query.isdigit():
            cur = conn.execute("SELECT * FROM products WHERE product_id=?", (int(query),))
            product_result = cur.fetchone()
            if product_result:
                results.append(_row_to_dict(product_result))
        
        # Remove duplicates by product_id
        seen = set()
        unique = []
        for r in results:
            pid = r.get("product_id")
            if pid not in seen:
                seen.add(pid)
                unique.append(r)
        return unique
    except Exception as e:
        print(f"خطأ في البحث عن المنتجات: {e}")
        return []

def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
    """Get product by ID."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM products WHERE product_id=?", (int(product_id),))
        row = cur.fetchone()
        return _row_to_dict(row) if row else None
    except Exception:
        return None

def get_products() -> List[Dict[str, Any]]:
    """Get all products."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM products ORDER BY name")
        return [_row_to_dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"خطأ في الحصول على المنتجات: {e}")
        return []

def get_all_products() -> List[Dict[str, Any]]:
    """Get all products (alias for get_products)."""
    return get_products()

def get_all_customers() -> List[Dict[str, Any]]:
    """Get all customers (alias for get_customers)."""
    return get_customers()

def get_all_invoices() -> List[Dict[str, Any]]:
    """Get all invoices (alias for get_invoices)."""
    return get_invoices()

def update_product_quantity(product_id: int, new_quantity: int) -> bool:
    """Update product quantity."""
    try:
        conn = _connect()
        cur = conn.execute(
            "UPDATE products SET quantity=? WHERE product_id=?",
            (int(new_quantity), int(product_id))
        )
        conn.commit()
        return cur.rowcount > 0
    except Exception:
        return False

def mark_invoice_paid(invoice_id: int) -> bool:
    """Mark an invoice as paid."""
    try:
        conn = _connect()
        # Get invoice details first
        cur = conn.execute("SELECT total, customer_name, paid_amount FROM invoices WHERE invoice_id=?", (int(invoice_id),))
        row = cur.fetchone()
        if not row:
            return False
        
        total = float(row[0])
        customer_name = row[1]
        current_paid = float(row[2] or 0)
        
        # Mark as fully paid
        cur = conn.execute(
            "UPDATE invoices SET paid=1, paid_amount=?, remaining_amount=0 WHERE invoice_id=?",
            (total, int(invoice_id))
        )
        
        if cur.rowcount > 0 and customer_name:
            # Update customer debt (subtract the remaining amount)
            remaining_payment = total - current_paid
            conn.execute(
                "UPDATE customers SET current_debt = MAX(0, current_debt - ?) WHERE name=?",
                (remaining_payment, customer_name)
            )
        
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print(f"خطأ في تحديث حالة الدفع: {e}")
        return False

def update_invoice_payment_status(invoice_id: int, paid_status: bool) -> bool:
    """Update invoice payment status."""
    try:
        conn = _connect()
        cur = conn.execute(
            "UPDATE invoices SET paid=? WHERE invoice_id=?",
            (1 if paid_status else 0, int(invoice_id))
        )
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print(f"خطأ في تحديث حالة الدفع: {e}")
        return False

# Customers
def add_customer(name: str, phone: str, address: str, current_debt: float = 0.0) -> int:
    """Add a new customer."""
    try:
        if current_debt < 0:
            print(f"خطأ: لا يمكن أن تكون الديون أقل من صفر. القيمة المدخلة: {current_debt}")
            return 0
        
        conn = _connect()
        
        # تحقق من عدم وجود عميل بنفس الاسم
        existing = conn.execute("SELECT customer_id FROM customers WHERE name = ?", (name,)).fetchone()
        if existing:
            print(f"خطأ: يوجد عميل باسم '{name}' بالفعل")
            return 0
        conn.execute(
            "INSERT INTO customers(name, phone, address, current_debt) VALUES(?, ?, ?, ?)",
            (name, phone, address, float(current_debt))
        )
        conn.commit()
        return 1
    except Exception:
        return 0

def update_customer(customer_name: str, updates: Union[dict, str], phone: str = None, address: str = None, current_debt: float = None) -> bool:
    """Update a customer with flexible fields. Preserves existing data for fields not being updated."""
    try:
        # Handle legacy call signature: update_customer(name, phone, address, debt)
        if isinstance(updates, str) and phone is not None:
            # This is the legacy call: update_customer(name, phone, address, debt)
            # updates is phone, phone is address, address is current_debt
            updates = {
                "phone": updates,        # updates parameter is actually phone
                "address": phone,       # phone parameter is actually address  
                "current_debt": address # address parameter is actually current_debt
            }
        elif isinstance(updates, dict):
            # This is the new call: update_customer(name, {"phone": "...", "address": "..."})
            pass  # updates is already a dictionary
        else:
            return False
        
        if 'current_debt' in updates and updates['current_debt'] < 0:
            print(f"خطأ: لا يمكن أن تكون الديون أقل من صفر. القيمة المدخلة: {updates['current_debt']}")
            return False
        
        conn = _connect()
        
        # Get current customer data first to preserve existing values
        cur = conn.execute("SELECT phone, address, current_debt FROM customers WHERE name=?", (customer_name,))
        current_data = cur.fetchone()
        if not current_data:
            return False  # Customer not found
        
        # Prepare the update with current values as defaults
        final_updates = {
            'phone': current_data[0] or '',
            'address': current_data[1] or '',
            'current_debt': current_data[2] or 0.0
        }
        
        # Override with new values only for fields that are being updated
        for key, value in updates.items():
            if key in ['phone', 'address', 'current_debt']:
                final_updates[key] = value
        
        # Update all fields to ensure nothing gets lost
        cur = conn.execute(
            "UPDATE customers SET phone=?, address=?, current_debt=? WHERE name=?",
            (final_updates['phone'], final_updates['address'], final_updates['current_debt'], customer_name)
        )
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print(f"خطأ في تحديث العميل: {e}")
        return False

def update_customer_legacy(customer_name: str, phone: str, address: str, current_debt: float) -> bool:
    """Legacy update customer function for backward compatibility."""
    return update_customer(customer_name, {
        "phone": phone,
        "address": address,
        "current_debt": current_debt
    })

def delete_customer(customer_name: str) -> bool:
    """Delete a customer and all related invoices."""
    try:
        conn = _connect()
        
        # Temporarily disable foreign key constraints
        conn.execute("PRAGMA foreign_keys = OFF;")
        
        # Get only UNPAID invoices for this customer (paid invoices should not restore quantities)
        cur = conn.execute(
            "SELECT invoice_id FROM invoices WHERE customer_name=? AND paid=0", 
            (customer_name,)
        )
        unpaid_invoice_ids = [row[0] for row in cur.fetchall()]
        
        # Get all invoices (for deletion)
        cur = conn.execute("SELECT invoice_id FROM invoices WHERE customer_name=?", (customer_name,))
        all_invoice_ids = [row[0] for row in cur.fetchall()]
        
        # Restore product quantities ONLY for unpaid invoices
        for invoice_id in unpaid_invoice_ids:
            # Get invoice items
            cur = conn.execute(
                "SELECT product_id, quantity FROM invoice_items WHERE invoice_id=?", 
                (invoice_id,)
            )
            items = cur.fetchall()
            
            # Restore product quantities
            for item in items:
                product_id = item[0]
                quantity_sold = item[1]
                if product_id and quantity_sold > 0:
                    # Get current product quantity
                    cur2 = conn.execute("SELECT quantity FROM products WHERE product_id=?", (product_id,))
                    product_row = cur2.fetchone()
                    if product_row:
                        old_quantity = product_row[0]
                        new_quantity = old_quantity + quantity_sold
                        conn.execute(
                            "UPDATE products SET quantity=? WHERE product_id=?",
                            (new_quantity, product_id)
                        )
        
        print(f"تم استرداد كميات المنتجات من {len(unpaid_invoice_ids)} فاتورة غير مدفوعة فقط")
        print(f"لم يتم استرداد كميات من {len(all_invoice_ids) - len(unpaid_invoice_ids)} فاتورة مدفوعة")
        
        # Delete invoice items first (for all invoices)
        for invoice_id in all_invoice_ids:
            conn.execute("DELETE FROM invoice_items WHERE invoice_id=?", (invoice_id,))
        
        # Delete invoices
        conn.execute("DELETE FROM invoices WHERE customer_name=?", (customer_name,))
        
        # Finally delete the customer
        cur = conn.execute("DELETE FROM customers WHERE name=?", (customer_name,))
        
        # Re-enable foreign key constraints
        conn.execute("PRAGMA foreign_keys = ON;")
        
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print(f"خطأ في حذف العميل: {e}")
        # Make sure to re-enable foreign keys even on error
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.commit()
        except:
            pass
        return False

def search_customers(query: str) -> List[Dict[str, Any]]:
    """Search customers by name, phone, or address."""
    try:
        conn = _connect()
        if not query or query.strip() == "":
            cur = conn.execute("SELECT * FROM customers ORDER BY name")
            return [_row_to_dict(r) for r in cur.fetchall()]
        
        query = query.strip()
        
        # Search by name, phone, or address (case-insensitive)
        cur = conn.execute(
            """SELECT * FROM customers 
               WHERE LOWER(name) LIKE LOWER(?) 
                  OR LOWER(phone) LIKE LOWER(?) 
                  OR LOWER(address) LIKE LOWER(?) 
               ORDER BY name""", 
            (f"%{query}%", f"%{query}%", f"%{query}%")
        )
        return [_row_to_dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"خطأ في البحث عن العملاء: {e}")
        return []

def get_customer_by_name(customer_name: str) -> Optional[Dict[str, Any]]:
    """Get customer by name."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM customers WHERE name=?", (customer_name,))
        row = cur.fetchone()
        return _row_to_dict(row) if row else None
    except Exception as e:
        print(f"خطأ في الحصول على العميل: {e}")
        return None

def get_customers() -> List[Dict[str, Any]]:
    """Get all customers."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM customers ORDER BY name")
        return [_row_to_dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"خطأ في الحصول على العملاء: {e}")
        return []


def update_customer_debt(customer_name: str, new_debt: float) -> bool:
    """Update customer debt."""
    try:
        if new_debt < 0:
            print(f"خطأ: لا يمكن أن تكون الديون أقل من صفر. القيمة المدخلة: {new_debt}")
            return False
        
        conn = _connect()
        cur = conn.execute(
            "UPDATE customers SET current_debt=? WHERE name=?",
            (float(new_debt), customer_name)
        )
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print(f"خطأ في تحديث ديون العميل: {e}")
        return False

# Invoices
def add_invoice(customer_name: str, items: List[Dict[str, Any]], total: float) -> int:
    """Add a new invoice."""
    try:
        conn = _connect()
        
        # Check if customer exists
        customer = get_customer_by_name(customer_name)
        if not customer:
            print(f"خطأ: العميل '{customer_name}' غير موجود")
            return 0
            
        now = datetime.now()
        
        # Insert invoice
        cur = conn.execute(
            "INSERT INTO invoices(customer_name, total, paid_amount, remaining_amount, date, date_formatted, paid) VALUES(?, ?, ?, ?, ?, ?, ?)",
            (customer_name, float(total), 0.0, float(total), now.isoformat(), now.strftime("%Y-%m-%dT%H:%M"), 0)
        )
        invoice_id = cur.lastrowid
        
        # Insert invoice items
        for item in items:
            product_id = item.get("product_id")
            product_name = item.get("name", "")
            quantity = item.get("qty", item.get("quantity", 0))
            price = item.get("price", 0.0)
            total_price = float(price) * int(quantity)
            
            # Check if product exists
            if product_id:
                product = get_product_by_id(product_id)
                if not product:
                    print(f"خطأ: المنتج برقم {product_id} غير موجود")
                    return 0
            
            conn.execute(
                "INSERT INTO invoice_items(invoice_id, product_id, product_name, quantity, price, total_price) VALUES(?, ?, ?, ?, ?, ?)",
                (invoice_id, product_id, product_name, int(quantity), float(price), total_price)
            )
            
            # Update product quantities
            if product_id and quantity > 0:
                product = get_product_by_id(product_id)
                if product:
                    old_quantity = product["quantity"]
                    new_quantity = max(0, old_quantity - quantity)
                    update_product_quantity(product_id, new_quantity)
        
        # Update customer debt
        customer = get_customer_by_name(customer_name)
        if customer:
            old_debt = customer.get("current_debt", 0)
            new_debt = old_debt + total
            update_customer_debt(customer_name, new_debt)
        
        conn.commit()
        return invoice_id
    except Exception as e:
        print(f"خطأ في إضافة الفاتورة: {e}")
        return 0

def _get_invoice_items(conn: sqlite3.Connection, invoice_id: int) -> List[Dict[str, Any]]:
    """Get items for an invoice."""
    cur = conn.execute(
        "SELECT product_id, product_name as name, quantity as qty, price, total_price FROM invoice_items WHERE invoice_id=?",
        (invoice_id,)
    )
    return [_row_to_dict(r) for r in cur.fetchall()]

def get_invoices() -> List[Dict[str, Any]]:
    """Get all invoices with embedded items."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM invoices ORDER BY date DESC")
        invoices = []
        for row in cur.fetchall():
            invoice = _row_to_dict(row)
            # Convert date string back to datetime if needed
            if 'date' in invoice and isinstance(invoice['date'], str):
                try:
                    invoice['date'] = datetime.fromisoformat(invoice['date'])
                except:
                    pass
            # Get items for this invoice
            invoice['items'] = _get_invoice_items(conn, invoice['invoice_id'])
            invoices.append(invoice)
        return invoices
    except Exception as e:
        print(f"خطأ في الحصول على الفواتير: {e}")
        return []

def get_invoice_by_id(invoice_id: int) -> Optional[Dict[str, Any]]:
    """Get invoice by ID with embedded items."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM invoices WHERE invoice_id=?", (int(invoice_id),))
        row = cur.fetchone()
        if not row:
            return None
        
        invoice = _row_to_dict(row)
        # Convert date string back to datetime if needed
        if 'date' in invoice and isinstance(invoice['date'], str):
            try:
                invoice['date'] = datetime.fromisoformat(invoice['date'])
            except:
                pass
        # Get items for this invoice
        invoice['items'] = _get_invoice_items(conn, invoice_id)
        return invoice
    except Exception as e:
        print(f"خطأ في الحصول على الفاتورة: {e}")
        return None

def get_customer_invoices(customer_name: str) -> List[Dict[str, Any]]:
    """Get invoices for a specific customer with embedded items."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT * FROM invoices WHERE customer_name=? ORDER BY date DESC", (customer_name,))
        invoices = []
        for row in cur.fetchall():
            invoice = _row_to_dict(row)
            # Convert date string back to datetime if needed
            if 'date' in invoice and isinstance(invoice['date'], str):
                try:
                    invoice['date'] = datetime.fromisoformat(invoice['date'])
                except:
                    pass
            # Get items for this invoice
            invoice['items'] = _get_invoice_items(conn, invoice['invoice_id'])
            invoices.append(invoice)
        return invoices
    except Exception as e:
        print(f"خطأ في الحصول على فواتير العميل: {e}")
        return []


def get_customer_invoices_by_status(customer_name: str, paid_status: bool) -> List[Dict[str, Any]]:
    """Get customer invoices by payment status."""
    try:
        conn = _connect()
        cur = conn.execute(
            "SELECT * FROM invoices WHERE customer_name=? AND paid=? ORDER BY date DESC",
            (customer_name, 1 if paid_status else 0)
        )
        invoices = []
        for row in cur.fetchall():
            invoice = _row_to_dict(row)
            if 'date' in invoice and isinstance(invoice['date'], str):
                try:
                    invoice['date'] = datetime.fromisoformat(invoice['date'])
                except:
                    pass
            invoice['items'] = _get_invoice_items(conn, invoice['invoice_id'])
            invoices.append(invoice)
        return invoices
    except Exception as e:
        print(f"خطأ في الحصول على فواتير العميل: {e}")
        return []

def update_invoice(invoice_id: int, customer_name: str, items: List[Dict[str, Any]], total: float) -> bool:
    """Update an existing invoice."""
    try:
        conn = _connect()
        # Get original invoice
        original_invoice = get_invoice_by_id(invoice_id)
        if not original_invoice:
            return False
        
        # Restore original product quantities
        for item in original_invoice.get("items", []):
            product_id = item.get("product_id")
            quantity_sold = item.get("qty", item.get("quantity", 0))
            if product_id and quantity_sold > 0:
                product = get_product_by_id(product_id)
                if product:
                    old_quantity = product["quantity"]
                    new_quantity = old_quantity + quantity_sold
                    update_product_quantity(product_id, new_quantity)
        
        # Update the invoice
        now = datetime.now()
        current_paid = original_invoice.get("paid_amount", 0)
        new_remaining = total - current_paid
        
        cur = conn.execute(
            "UPDATE invoices SET customer_name=?, total=?, remaining_amount=?, paid=?, date=?, date_formatted=? WHERE invoice_id=?",
            (customer_name, float(total), new_remaining, 1 if new_remaining <= 0.01 else 0, 
             now.isoformat(), now.strftime("%Y-%m-%dT%H:%M"), int(invoice_id))
        )
        
        if cur.rowcount > 0:
            # Delete old items and insert new ones
            conn.execute("DELETE FROM invoice_items WHERE invoice_id=?", (int(invoice_id),))
            
            for item in items:
                product_id = item.get("product_id")
                product_name = item.get("name", "")
                quantity = item.get("qty", item.get("quantity", 0))
                price = item.get("price", 0.0)
                total_price = float(price) * int(quantity)
                
                conn.execute(
                    "INSERT INTO invoice_items(invoice_id, product_id, product_name, quantity, price, total_price) VALUES(?, ?, ?, ?, ?, ?)",
                    (int(invoice_id), product_id, product_name, int(quantity), float(price), total_price)
                )
                
                # Update product quantities with new items
                if product_id and quantity > 0:
                    product = get_product_by_id(product_id)
                    if product:
                        old_quantity = product["quantity"]
                        new_quantity = old_quantity - quantity
                        update_product_quantity(product_id, new_quantity)
            
            # Update customer debt
            old_total = original_invoice.get("total", 0)
            difference = total - old_total
            if difference != 0:
                customer = get_customer_by_name(customer_name)
                if customer:
                    old_debt = customer.get("current_debt", 0)
                    new_debt = max(0, old_debt + difference)
                    update_customer_debt(customer_name, new_debt)
            
            conn.commit()
            return True
        return False
    except Exception as e:
        print(f"خطأ في تحديث الفاتورة: {e}")
        return False

def add_payment_to_invoice(invoice_id: int, payment_amount: float) -> bool:
    """Add payment to an invoice."""
    try:
        conn = _connect()
        # Get current invoice data
        cur = conn.execute(
            "SELECT paid_amount, total, customer_name FROM invoices WHERE invoice_id=?",
            (int(invoice_id),)
        )
        row = cur.fetchone()
        if not row:
            return False
        
        current_paid = float(row[0] or 0)
        total = float(row[1])
        customer_name = row[2]
        
        new_paid = current_paid + payment_amount
        remaining = total - new_paid
        
        # Update invoice
        cur = conn.execute(
            "UPDATE invoices SET paid_amount=?, remaining_amount=?, paid=? WHERE invoice_id=?",
            (new_paid, remaining, 1 if remaining <= 0.01 else 0, int(invoice_id))
        )
        
        if cur.rowcount > 0:
            # Update customer debt
            if customer_name:
                customer = get_customer_by_name(customer_name)
                if customer:
                    old_debt = customer.get("current_debt", 0)
                    new_debt = max(0, old_debt - payment_amount)
                    update_customer_debt(customer_name, new_debt)
            
            conn.commit()
            return True
        return False
    except Exception as e:
        print(f"خطأ في إضافة دفعة للفاتورة: {e}")
        return False

def delete_invoice(invoice_id: int) -> bool:
    """Delete an invoice and restore product quantities only if unpaid."""
    try:
        conn = _connect()
        # Get the invoice to restore product quantities
        invoice = get_invoice_by_id(invoice_id)
        if not invoice:
            return False
        
        # Restore product quantities ONLY if invoice is not paid
        is_paid = invoice.get("paid", False)
        if not is_paid:
            print(f"فاتورة غير مدفوعة - سيتم استرداد كميات المنتجات")
            for item in invoice.get("items", []):
                product_id = item.get("product_id")
                quantity_sold = item.get("qty", item.get("quantity", 0))
                if product_id and quantity_sold > 0:
                    product = get_product_by_id(product_id)
                    if product:
                        old_quantity = product["quantity"]
                        new_quantity = old_quantity + quantity_sold
                        update_product_quantity(product_id, new_quantity)
        else:
            print(f"فاتورة مدفوعة - لن يتم استرداد كميات المنتجات")
        
        # Update customer debt ONLY if invoice was not paid
        customer_name = invoice.get("customer_name")
        if customer_name and not is_paid:
            customer = get_customer_by_name(customer_name)
            if customer:
                old_debt = customer.get("current_debt", 0)
                invoice_total = invoice.get("total", 0)
                new_debt = max(0, old_debt - invoice_total)
                update_customer_debt(customer_name, new_debt)
                print(f"تم تحديث ديون العميل: {old_debt} - {invoice_total} = {new_debt}")
        elif customer_name and is_paid:
            print(f"فاتورة مدفوعة - لن يتم تغيير ديون العميل")
        
        # Delete invoice items first (due to foreign key)
        conn.execute("DELETE FROM invoice_items WHERE invoice_id=?", (int(invoice_id),))
        
        # Delete the invoice
        cur = conn.execute("DELETE FROM invoices WHERE invoice_id=?", (int(invoice_id),))
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print(f"خطأ في حذف الفاتورة: {e}")
        return False

def update_customer_debt_from_unpaid_invoices(customer_name: str) -> bool:
    """Update customer debt based on unpaid invoices."""
    try:
        unpaid_invoices = get_customer_invoices_by_status(customer_name, False)
        total_debt = sum(invoice.get("remaining_amount", invoice.get("total", 0)) for invoice in unpaid_invoices)
        return update_customer_debt(customer_name, total_debt)
    except Exception as e:
        print(f"خطأ في تحديث ديون العميل: {e}")
        return False

def delete_old_paid_invoices() -> int:
    """Delete paid invoices older than one month."""
    try:
        conn = _connect()
        one_month_ago = datetime.now() - timedelta(days=30)
        
        # Delete invoice items first
        conn.execute(
            "DELETE FROM invoice_items WHERE invoice_id IN (SELECT invoice_id FROM invoices WHERE paid=1 AND date < ?)",
            (one_month_ago.isoformat(),)
        )
        
        # Delete invoices
        cur = conn.execute(
            "DELETE FROM invoices WHERE paid=1 AND date < ?",
            (one_month_ago.isoformat(),)
        )
        
        conn.commit()
        return cur.rowcount
    except Exception as e:
        print(f"خطأ في حذف الفواتير القديمة: {e}")
        return 0

def clear_all_data():
    """مسح جميع البيانات من قاعدة البيانات"""
    try:
        conn = _connect()
        
        # مسح جميع الجداول (بالترتيب الصحيح بسبب Foreign Keys)
        conn.execute("DELETE FROM invoice_items")
        conn.execute("DELETE FROM invoices")
        conn.execute("DELETE FROM customers")
        conn.execute("DELETE FROM products")
        
        # إعادة تعيين المعرفات التلقائية
        conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('products', 'customers', 'invoices', 'invoice_items')")
        
        conn.commit()
        print("✅ تم مسح جميع البيانات بنجاح")
        return True
        
    except Exception as e:
        print(f"⚠️ خطأ في مسح البيانات: {e}")
        return False