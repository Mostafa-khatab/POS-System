from fpdf import FPDF
import os
import sys
from typing import List, Dict, Any
from datetime import datetime

class ArabicPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.arabic_font_loaded = False
        self._load_arabic_font()
    
    def _load_arabic_font(self):
        """Load Arabic font from fonts folder next to the program."""
        try:
            # تحديد مسار مجلد fonts بجانب البرنامج
            # في حالة PyInstaller يكون في _MEIPASS
            # في حالة التطوير يكون في مجلد المشروع
            if hasattr(sys, '_MEIPASS'):
                # عند التشغيل من EXE
                base_dir = sys._MEIPASS
            else:
                # عند التطوير
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
            font_path = os.path.join(base_dir, 'fonts', 'Amiri-Regular.ttf')
            
            if os.path.exists(font_path):
                try:
                    self.add_font('Arabic', '', font_path, uni=True)
                    self.arabic_font_loaded = True
                    print(f"✅ تم تحميل الخط العربي بنجاح من: {font_path}")
                except Exception as e:
                    print(f"❌ ERROR: فشل في تحميل الخط العربي من {font_path}: {e}")
                    self.arabic_font_loaded = False
            else:
                print(f"❌ ERROR: لم يتم العثور على الخط العربي في المسار: {font_path}")
                print("❌ ERROR: تأكد من وجود ملف Amiri-Regular.ttf في مجلد fonts بجانب البرنامج")
                self.arabic_font_loaded = False
                
        except Exception as e:
            print(f"❌ ERROR: خطأ عام في تحميل الخط العربي: {e}")
            self.arabic_font_loaded = False
    
    def header(self):
        if self.arabic_font_loaded:
            self.set_font('Arabic', '', 16)
        else:
            self.set_font('Arial', 'B', 16)
        
        # Shop name and info
        self.cell(0, 10, 'معرض الأخوة', 0, 1, 'C')
        self.cell(0, 8, '01023401887', 0, 1, 'C')
        self.ln(10)
    
    def footer(self):
        self.set_y(-15)
        if self.arabic_font_loaded:
            self.set_font('Arabic', '', 8)
        else:
            self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'صفحة {self.page_no()}', 0, 0, 'C')

def export_invoice_pdf(path: str, invoice: Dict[str, Any]):
    """Export invoice to PDF."""
    try:
        pdf = ArabicPDF()
        pdf.add_page()
        
        # Header
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', 'B', 14)
        else:
            pdf.set_font('Arial', 'B', 14)
        
        pdf.cell(0, 10, f'فاتورة رقم: {invoice["invoice_id"]}', 0, 1, 'R')
        pdf.cell(0, 8, f'العميل: {invoice["customer_name"]}', 0, 1, 'R')
        
        # Date and time
        date_str = invoice.get("date_formatted", "")
        if date_str:
            pdf.cell(0, 8, f'التاريخ: {date_str}', 0, 1, 'R')
        
        pdf.ln(10)
        
        # Items table
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', 'B', 12)
        else:
            pdf.set_font('Arial', 'B', 12)
        
        # Table headers
        pdf.cell(40, 10, 'المنتج', 1, 0, 'C')
        pdf.cell(20, 10, 'الكمية', 1, 0, 'C')
        pdf.cell(30, 10, 'السعر', 1, 0, 'C')
        pdf.cell(30, 10, 'المجموع', 1, 1, 'C')
        
        # Items
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', '', 10)
        else:
            pdf.set_font('Arial', '', 10)
        
        total = 0
        for item in invoice.get("items", []):
            name = item.get("name", "")
            qty = item.get("qty", item.get("quantity", 0))
            price = float(item.get("price", 0))
            item_total = price * qty
            total += item_total
            
            pdf.cell(40, 8, name, 1, 0, 'C')
            pdf.cell(20, 8, str(qty), 1, 0, 'C')
            pdf.cell(30, 8, f"{price:.2f} جنيه", 1, 0, 'C')
            pdf.cell(30, 8, f"{item_total:.2f} جنيه", 1, 1, 'C')
        
        # Total
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', 'B', 12)
        else:
            pdf.set_font('Arial', 'B', 12)
        
        pdf.cell(90, 10, 'الإجمالي:', 1, 0, 'R')
        pdf.cell(30, 10, f"{total:.2f} جنيه", 1, 1, 'C')
        
        # Payment details
        paid_amount = invoice.get("paid_amount", 0)
        remaining_amount = invoice.get("remaining_amount", total)
        
        if paid_amount > 0:
            pdf.ln(5)
            if pdf.arabic_font_loaded:
                pdf.set_font('Arabic', '', 12)
            else:
                pdf.set_font('Arial', 'B', 12)
            
            # Payment details table
            pdf.cell(60, 10, 'تفاصيل الدفع', 1, 0, 'C')
            pdf.cell(30, 10, 'المبلغ', 1, 0, 'C')
            pdf.cell(30, 10, 'الحالة', 1, 1, 'C')
            
            if pdf.arabic_font_loaded:
                pdf.set_font('Arabic', '', 10)
            else:
                pdf.set_font('Arial', '', 10)
            
            pdf.cell(60, 8, 'المبلغ المدفوع', 1, 0, 'R')
            pdf.cell(30, 8, f"{paid_amount:.2f} جنيه", 1, 0, 'C')
            pdf.cell(30, 8, 'مدفوع', 1, 1, 'C')
            
            if remaining_amount > 0:
                pdf.cell(60, 8, 'المبلغ المتبقي', 1, 0, 'R')
                pdf.cell(30, 8, f"{remaining_amount:.2f} جنيه", 1, 0, 'C')
                pdf.cell(30, 8, 'غير مدفوع', 1, 1, 'C')
            else:
                pdf.cell(60, 8, 'المبلغ المتبقي', 1, 0, 'R')
                pdf.cell(30, 8, '0.00 جنيه', 1, 0, 'C')
                pdf.cell(30, 8, 'مدفوع بالكامل', 1, 1, 'C')
        
        # Payment status
        if invoice.get("paid", False):
            pdf.ln(5)
            if pdf.arabic_font_loaded:
                pdf.set_font('Arabic', '', 14)
            else:
                pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, '✅ تم الدفع بالكامل', 0, 1, 'C')
        elif paid_amount > 0:
            pdf.ln(5)
            if pdf.arabic_font_loaded:
                pdf.set_font('Arabic', '', 12)
            else:
                pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, '⚠️ دفع جزئي', 0, 1, 'C')
        
        pdf.output(path)
        # print(f"تم إنشاء PDF الفاتورة: {path}")
        return True
        
    except Exception as e:
        print(f"خطأ في إنشاء PDF الفاتورة: {e}")
        return False

def export_products_pdf(path: str, products: List[Dict[str, Any]]):
    """Export products to PDF."""
    try:
        pdf = ArabicPDF()
        pdf.add_page()
        
        # Header
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', 'B', 16)
        else:
            pdf.set_font('Arial', 'B', 16)
        
        pdf.cell(0, 10, 'قائمة المنتجات', 0, 1, 'C')
        pdf.ln(10)
        
        # Products table
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', 'B', 12)
        else:
            pdf.set_font('Arial', 'B', 12)
        
        # Table headers
        pdf.cell(30, 10, 'كود الصنف', 1, 0, 'C')
        pdf.cell(80, 10, 'الاسم', 1, 0, 'C')
        pdf.cell(30, 10, 'السعر', 1, 0, 'C')
        pdf.cell(30, 10, 'الكمية', 1, 0, 'C')
        
        # Products
        if pdf.arabic_font_loaded:
            pdf.set_font('Arabic', '', 10)
        else:
            pdf.set_font('Arial', '', 10)
        
        for product in products:
            pdf.cell(30, 8, str(product.get("product_id", "")), 1, 0, 'C')
            pdf.cell(80, 8, product.get("name", ""), 1, 0, 'C')
            pdf.cell(30, 8, f"{product.get('price', 0):.2f} جنيه", 1, 0, 'C')
            pdf.cell(30, 8, str(product.get("quantity", 0)), 1, 0, 'C')
        
        pdf.output(path)
        # print(f"تم إنشاء PDF المنتجات: {path}")
        return True
        
    except Exception as e:
        print(f"خطأ في إنشاء PDF المنتجات: {e}")
        return False