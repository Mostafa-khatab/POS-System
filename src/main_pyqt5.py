from __future__ import annotations

"""
Entry point for the Car Spare Parts Shop Management System.
Creates Mongo connection, bootstraps admin, and launches Arabic PySide6 UI.
"""

import sys
from PyQt5.QtWidgets import QApplication

from . import db as db_layer
from .ui_pyqt5 import MainWindow, LoginWindow, apply_modern_style
from .pdf_utils import export_invoice_pdf, export_products_pdf
from .excel_utils import export_invoice_to_excel, export_products_to_excel, export_invoice_to_pdf_via_excel, export_products_to_pdf_via_excel


class Actions:
    """Facade that UI calls. Bridges UI and data/PDF layers."""

    def __init__(self):
        self.db = db_layer.get_db()
        db_layer.init_db()
        
        # حذف الفواتير المدفوعة القديمة تلقائياً عند بدء البرنامج
        try:
            deleted_count = db_layer.delete_old_paid_invoices()
            if deleted_count > 0:
                print(f"🧹 تم حذف {deleted_count} فاتورة مدفوعة قديمة تلقائياً")
        except Exception as e:
            print(f"⚠️ خطأ في تنظيف الفواتير القديمة: {e}")
        
        self.main_window = None  # سيتم تعيينه من MainWindow

    # Auth
    def verify_admin_password(self, password: str) -> bool:
        return db_layer.verify_admin_password("admin", password)

    def update_admin_password(self, new_password: str) -> bool:
        return db_layer.update_admin_password("admin", new_password)

    # Products
    def add_product(self, name: str, price: float, quantity: int, image_path: str | None = None) -> int:
        result = db_layer.add_product(name, price, quantity, image_path or "")
        return 1 if result else 0

    def update_product(self, product_id: int, fields):
        return db_layer.update_product(product_id, fields.get("name", ""), fields.get("price", 0), fields.get("quantity", 0), fields.get("image_path", ""))

    def delete_product(self, product_id: int):
        return db_layer.delete_product(product_id)

    def search_products(self, query: str):
        return db_layer.search_products(query or "")

    def get_product_by_id(self, product_id: int):
        return db_layer.get_product_by_id(product_id)

    # Customers
    def add_customer(self, name: str, phone: str, address: str, current_debt: float = 0.0):
        return db_layer.add_customer(name, phone, address, current_debt)

    def update_customer(self, customer_name, fields):
        phone = fields.get("phone", "")
        address = fields.get("address", "")
        current_debt = fields.get("current_debt", 0)
        return db_layer.update_customer(customer_name, phone, address, current_debt)

    def delete_customer(self, customer_name):
        return db_layer.delete_customer(customer_name)

    def search_customers(self, query: str):
        return db_layer.search_customers(query or "")

    # Invoices
    def create_invoice(self, customer_name: str, items):
        total = sum(float(item.get("price", 0)) * int(item.get("qty", item.get("quantity", 0))) for item in items)
        return db_layer.add_invoice(customer_name, items, total)

    def list_invoices(self, limit: int = 100):
        return db_layer.get_invoices()[:limit]

    def export_pdf(self, invoice):
        import os
        from datetime import datetime
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        customer_name = invoice.get('customer_name', 'عميل')
        date_str = datetime.now().strftime("%Y%m%d")
        path = os.path.join(desktop_path, f"{customer_name}_{date_str}.pdf")
        export_invoice_pdf(path, invoice)

    def get_customer_invoices(self, customer_name: str):
        return db_layer.get_customer_invoices(customer_name)

    def get_customer_by_name(self, customer_name: str):
        return db_layer.get_customer_by_name(customer_name)

    def get_customers(self):
        return db_layer.get_customers()

    def get_products(self):
        return db_layer.get_products()

    def mark_invoice_paid(self, invoice_id: int):
        return db_layer.mark_invoice_paid(invoice_id)
    
    def update_invoice_payment_status(self, invoice_id: int, paid_status: bool):
        return db_layer.update_invoice_payment_status(invoice_id, paid_status)

    def update_invoice(self, invoice_id: int, customer_name: str, items, total: float):
        return db_layer.update_invoice(invoice_id, customer_name, items, total)

    def delete_invoice(self, invoice_id: int):
        return db_layer.delete_invoice(invoice_id)
    
    def add_payment_to_invoice(self, invoice_id: int, payment_amount: float):
        return db_layer.add_payment_to_invoice(invoice_id, payment_amount)

    def update_customer_debt_from_invoices(self, customer_name: str):
        return db_layer.update_customer_debt_from_unpaid_invoices(customer_name)
    
    def delete_old_paid_invoices(self):
        """حذف الفواتير المدفوعة القديمة (أكثر من شهر)"""
        return db_layer.delete_old_paid_invoices()

    def export_products_pdf(self):
        import os
        from datetime import datetime
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        date_str = datetime.now().strftime("%Y%m%d")
        path = os.path.join(desktop_path, f"المنتجات_{date_str}.pdf")
        products = db_layer.get_products()
        export_products_pdf(path, products)

    def get_customer_invoices_by_status(self, customer_name: str, paid_status: bool = None):
        """Get customer invoices filtered by payment status."""
        return db_layer.get_customer_invoices_by_status(customer_name, paid_status)

    def delete_old_paid_invoices(self, days_old: int = 30):
        """Delete paid invoices older than specified days."""
        return db_layer.delete_old_paid_invoices()

    def export_invoice_excel(self, invoice):
        """Export invoice to Excel with Arabic support."""
        import os
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        path = os.path.join(desktop_path, f"invoice_{invoice['invoice_id']}.xlsx")
        export_invoice_to_excel(path, invoice)
        return path

    def export_products_excel(self):
        """Export products to Excel with Arabic support."""
        import os
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        path = os.path.join(desktop_path, "products_list.xlsx")
        products = db_layer.get_products()
        export_products_to_excel(path, products)
        return path

    def export_pdf_via_excel(self, invoice):
        """Export invoice to PDF directly using fpdf with Arabic font."""
        import os
        from datetime import datetime
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        customer_name = invoice.get('customer_name', 'عميل')
        date_str = datetime.now().strftime("%Y%m%d")
        path = os.path.join(desktop_path, f"{customer_name}_{date_str}.pdf")
        
        # استخدام PDF المباشر بدلاً من Excel
        success = export_invoice_pdf(path, invoice)
        if not success:
            raise Exception("فشل في إنشاء ملف PDF. تحقق من وجود الخط العربي.")
        
        return path

    def export_products_pdf_via_excel(self):
        """Export products to PDF directly using fpdf with Arabic font."""
        import os
        from datetime import datetime
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        date_str = datetime.now().strftime("%Y%m%d")
        path = os.path.join(desktop_path, f"المنتجات_{date_str}.pdf")
        products = db_layer.get_products()
        
        # استخدام PDF المباشر بدلاً من Excel
        success = export_products_pdf(path, products)
        if not success:
            raise Exception("فشل في إنشاء ملف PDF. تحقق من وجود الخط العربي.")
        
        return path


def main():
    app = QApplication(sys.argv)
    apply_modern_style(app)

    actions = Actions()

    def start_main_window():
        w = MainWindow(actions)
        w.show()
        app.main_window = w  # keep ref

    login = LoginWindow(actions, start_main_window)
    login.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()



