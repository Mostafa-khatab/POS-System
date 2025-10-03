"""
Excel utilities for exporting invoices and products with Arabic support.
Uses openpyxl and xlsxwriter for better Arabic text handling.
"""

import os
from typing import Dict, Any, List
from datetime import datetime


def export_invoice_to_excel(path: str, invoice: Dict[str, Any]) -> None:
    """Export a single invoice to Excel with Arabic support."""
    try:
        import xlsxwriter
        
        # Create workbook and worksheet
        workbook = xlsxwriter.Workbook(path)
        worksheet = workbook.add_worksheet('فاتورة')
        
        # Define formats
        title_format = workbook.add_format({
            'bold': True,
            'font_size': 16,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': '#2D9CDB',
            'font_color': 'white'
        })
        
        header_format = workbook.add_format({
            'bold': True,
            'font_size': 12,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': '#E2E8F0',
            'border': 1
        })
        
        data_format = workbook.add_format({
            'font_size': 11,
            'align': 'right',
            'valign': 'vcenter',
            'border': 1
        })
        
        center_format = workbook.add_format({
            'font_size': 11,
            'align': 'center',
            'valign': 'vcenter',
            'border': 1
        })
        
        # Shop info
        worksheet.merge_range('A1:D1', 'معرض الأخوة - فاتورة', title_format)
        worksheet.merge_range('A2:D2', 'هاتف: 01023401887', data_format)
        
        # Invoice details
        row = 4
        worksheet.write(row, 0, f"رقم الفاتورة: {invoice.get('invoice_id', '')}", header_format)
        worksheet.write(row, 2, f"التاريخ: {_format_date(invoice)}", header_format)
        row += 1
        worksheet.write(row, 0, f"الوقت: {_format_time(invoice)}", header_format)
        worksheet.write(row, 2, f"العميل: {invoice.get('customer_name', '')}", header_format)
        
        # Items table
        row += 3
        worksheet.write(row, 0, "المعرف", header_format)
        worksheet.write(row, 1, "الاسم", header_format)
        worksheet.write(row, 2, "الكمية", header_format)
        worksheet.write(row, 3, "السعر", header_format)
        worksheet.write(row, 4, "الإجمالي", header_format)
        
        # Items data
        total = 0
        for item in invoice.get("items", []):
            row += 1
            item_total = float(item.get("qty", 0)) * float(item.get("price", 0))
            total += item_total
            
            worksheet.write(row, 0, str(item.get("product_id", "")), center_format)
            worksheet.write(row, 1, item.get("name", ""), data_format)
            worksheet.write(row, 2, str(item.get("qty", "")), center_format)
            worksheet.write(row, 3, f"{item.get('price', 0)} جنيه", center_format)
            worksheet.write(row, 4, f"{item_total} جنيه", center_format)
        
        # Total
        row += 2
        worksheet.merge_range(f'A{row}:D{row}', f"الإجمالي الكلي: {total} جنيه", header_format)
        
        # Payment details
        row += 2
        paid_amount = invoice.get("paid_amount", 0)
        remaining_amount = invoice.get("remaining_amount", total)
        
        # Payment details table header
        payment_header_format = workbook.add_format({
            'bold': True,
            'font_size': 12,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': '#3498DB',
            'font_color': 'white',
            'border': 1
        })
        
        worksheet.write(row, 0, "تفاصيل الدفع", payment_header_format)
        worksheet.write(row, 1, "المبلغ", payment_header_format)
        worksheet.write(row, 2, "الحالة", payment_header_format)
        
        # Payment details data
        row += 1
        payment_data_format = workbook.add_format({
            'font_size': 11,
            'align': 'right',
            'valign': 'vcenter',
            'border': 1
        })
        
        payment_amount_format = workbook.add_format({
            'font_size': 11,
            'align': 'center',
            'valign': 'vcenter',
            'border': 1
        })
        
        payment_status_format = workbook.add_format({
            'font_size': 11,
            'align': 'center',
            'valign': 'vcenter',
            'border': 1
        })
        
        # المبلغ المدفوع
        worksheet.write(row, 0, "المبلغ المدفوع", payment_data_format)
        worksheet.write(row, 1, f"{paid_amount:.2f} جنيه", payment_amount_format)
        worksheet.write(row, 2, "مدفوع", payment_status_format)
        
        # المبلغ المتبقي
        row += 1
        worksheet.write(row, 0, "المبلغ المتبقي", payment_data_format)
        worksheet.write(row, 1, f"{remaining_amount:.2f} جنيه", payment_amount_format)
        if remaining_amount > 0:
            worksheet.write(row, 2, "غير مدفوع", payment_status_format)
        else:
            worksheet.write(row, 2, "مدفوع بالكامل", payment_status_format)
        
        # Overall payment status
        row += 2
        status = "مدفوعة" if invoice.get("paid", False) else "غير مدفوعة"
        status_color = "#27AE60" if invoice.get("paid", False) else "#EB5757"
        status_format = workbook.add_format({
            'bold': True,
            'font_size': 12,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': status_color,
            'font_color': 'white'
        })
        worksheet.merge_range(f'A{row}:D{row}', f"حالة الدفع: {status}", status_format)
        
        # Adjust column widths
        worksheet.set_column('A:A', 12)
        worksheet.set_column('B:B', 30)
        worksheet.set_column('C:C', 10)
        worksheet.set_column('D:D', 15)
        worksheet.set_column('E:E', 15)
        
        workbook.close()
        
    except ImportError:
        # Fallback to openpyxl if xlsxwriter is not available
        _export_invoice_openpyxl(path, invoice)


def export_products_to_excel(path: str, products: List[Dict[str, Any]]) -> None:
    """Export all products to Excel with Arabic support."""
    try:
        import xlsxwriter
        
        # Create workbook and worksheet
        workbook = xlsxwriter.Workbook(path)
        worksheet = workbook.add_worksheet('المنتجات')
        
        # Define formats
        title_format = workbook.add_format({
            'bold': True,
            'font_size': 16,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': '#2D9CDB',
            'font_color': 'white'
        })
        
        header_format = workbook.add_format({
            'bold': True,
            'font_size': 12,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': '#E2E8F0',
            'border': 1
        })
        
        data_format = workbook.add_format({
            'font_size': 11,
            'align': 'right',
            'valign': 'vcenter',
            'border': 1
        })
        
        center_format = workbook.add_format({
            'font_size': 11,
            'align': 'center',
            'valign': 'vcenter',
            'border': 1
        })
        
        # Title
        worksheet.merge_range('A1:D1', 'قائمة المنتجات - معرض الأخوة', title_format)
        worksheet.merge_range('A2:D2', 'هاتف: 01023401887 - العنوان: البدرشين', data_format)
        
        # Headers
        row = 3
        worksheet.write(row, 0, "المعرف", header_format)
        worksheet.write(row, 1, "الاسم", header_format)
        worksheet.write(row, 2, "السعر", header_format)
        worksheet.write(row, 3, "المخزون", header_format)
        
        # Products data
        for product in products:
            row += 1
            worksheet.write(row, 0, str(product.get("product_id", "")), center_format)
            worksheet.write(row, 1, product.get("name", ""), data_format)
            worksheet.write(row, 2, f"{product.get('price', 0)} جنيه", center_format)
            worksheet.write(row, 3, str(product.get("quantity", 0)), center_format)
        
        # Adjust column widths
        worksheet.set_column('A:A', 12)
        worksheet.set_column('B:B', 35)
        worksheet.set_column('C:C', 15)
        worksheet.set_column('D:D', 15)
        
        workbook.close()
        
    except ImportError:
        # Fallback to openpyxl if xlsxwriter is not available
        _export_products_openpyxl(path, products)


def _export_invoice_openpyxl(path: str, invoice: Dict[str, Any]) -> None:
    """Fallback export using openpyxl."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        
        wb = Workbook()
        ws = wb.active
        ws.title = "فاتورة"
        
        # Styles
        title_font = Font(bold=True, size=16, color="FFFFFF")
        title_fill = PatternFill(start_color="2D9CDB", end_color="2D9CDB", fill_type="solid")
        title_alignment = Alignment(horizontal="center", vertical="center")
        
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        data_alignment = Alignment(horizontal="right", vertical="center")
        center_alignment = Alignment(horizontal="center", vertical="center")
        
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Shop info
        ws.merge_cells('A1:D1')
        ws['A1'] = 'معرض الأخوة - فاتورة'
        ws['A1'].font = title_font
        ws['A1'].fill = title_fill
        ws['A1'].alignment = title_alignment
        
        ws.merge_cells('A2:D2')
        ws['A2'] = 'هاتف: 01023401887 - العنوان: البدرشين'
        ws['A2'].alignment = data_alignment
        
        # Invoice details
        row = 4
        ws[f'A{row}'] = f"رقم الفاتورة: {invoice.get('invoice_id', '')}"
        ws[f'A{row}'].font = header_font
        ws[f'A{row}'].fill = header_fill
        ws[f'A{row}'].alignment = header_alignment
        
        ws[f'C{row}'] = f"التاريخ: {_format_date(invoice)}"
        ws[f'C{row}'].font = header_font
        ws[f'C{row}'].fill = header_fill
        ws[f'C{row}'].alignment = header_alignment
        
        row += 1
        ws[f'A{row}'] = f"الوقت: {_format_time(invoice)}"
        ws[f'A{row}'].font = header_font
        ws[f'A{row}'].fill = header_fill
        ws[f'A{row}'].alignment = header_alignment
        
        ws[f'C{row}'] = f"العميل: {invoice.get('customer_name', '')}"
        ws[f'C{row}'].font = header_font
        ws[f'C{row}'].fill = header_fill
        ws[f'C{row}'].alignment = header_alignment
        
        # Items table
        row += 3
        headers = ["المعرف", "الاسم", "الكمية", "السعر", "الإجمالي"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = border
        
        # Items data
        total = 0
        for item in invoice.get("items", []):
            row += 1
            item_total = float(item.get("qty", 0)) * float(item.get("price", 0))
            total += item_total
            
            ws.cell(row=row, column=1, value=str(item.get("product_id", ""))).alignment = center_alignment
            ws.cell(row=row, column=2, value=item.get("name", "")).alignment = data_alignment
            ws.cell(row=row, column=3, value=str(item.get("qty", ""))).alignment = center_alignment
            ws.cell(row=row, column=4, value=f"{item.get('price', 0)} جنيه").alignment = center_alignment
            ws.cell(row=row, column=5, value=f"{item_total} جنيه").alignment = center_alignment
            
            # Add borders
            for col in range(1, 6):
                ws.cell(row=row, column=col).border = border
        
        # Total
        row += 2
        ws.merge_cells(f'A{row}:D{row}')
        ws[f'A{row}'] = f"الإجمالي الكلي: {total} جنيه"
        ws[f'A{row}'].font = header_font
        ws[f'A{row}'].fill = header_fill
        ws[f'A{row}'].alignment = header_alignment
        
        # Payment details
        row += 2
        paid_amount = invoice.get("paid_amount", 0)
        remaining_amount = invoice.get("remaining_amount", total)
        
        # Payment details table header
        payment_header_font = Font(bold=True, size=12, color="FFFFFF")
        payment_header_fill = PatternFill(start_color="3498DB", end_color="3498DB", fill_type="solid")
        payment_header_alignment = Alignment(horizontal="center", vertical="center")
        
        headers = ["تفاصيل الدفع", "المبلغ", "الحالة"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = payment_header_font
            cell.fill = payment_header_fill
            cell.alignment = payment_header_alignment
            cell.border = border
        
        # Payment details data
        row += 1
        payment_data_alignment = Alignment(horizontal="right", vertical="center")
        payment_amount_alignment = Alignment(horizontal="center", vertical="center")
        payment_status_alignment = Alignment(horizontal="center", vertical="center")
        
        # المبلغ المدفوع
        ws.cell(row=row, column=1, value="المبلغ المدفوع").alignment = payment_data_alignment
        ws.cell(row=row, column=2, value=f"{paid_amount:.2f} جنيه").alignment = payment_amount_alignment
        ws.cell(row=row, column=3, value="مدفوع").alignment = payment_status_alignment
        
        # Add borders for paid amount row
        for col in range(1, 4):
            ws.cell(row=row, column=col).border = border
        
        # المبلغ المتبقي
        row += 1
        ws.cell(row=row, column=1, value="المبلغ المتبقي").alignment = payment_data_alignment
        ws.cell(row=row, column=2, value=f"{remaining_amount:.2f} جنيه").alignment = payment_amount_alignment
        if remaining_amount > 0:
            ws.cell(row=row, column=3, value="غير مدفوع").alignment = payment_status_alignment
        else:
            ws.cell(row=row, column=3, value="مدفوع بالكامل").alignment = payment_status_alignment
        
        # Add borders for remaining amount row
        for col in range(1, 4):
            ws.cell(row=row, column=col).border = border
        
        # Overall payment status
        row += 2
        status = "مدفوعة" if invoice.get("paid", False) else "غير مدفوعة"
        status_color = "27AE60" if invoice.get("paid", False) else "EB5757"
        status_fill = PatternFill(start_color=status_color, end_color=status_color, fill_type="solid")
        
        ws.merge_cells(f'A{row}:D{row}')
        ws[f'A{row}'] = f"حالة الدفع: {status}"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="FFFFFF")
        ws[f'A{row}'].fill = status_fill
        ws[f'A{row}'].alignment = header_alignment
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 15
        
        wb.save(path)
        
    except ImportError:
        raise Exception("لا يمكن تصدير إلى Excel. تأكد من تثبيت openpyxl أو xlsxwriter")


def _export_products_openpyxl(path: str, products: List[Dict[str, Any]]) -> None:
    """Fallback export products using openpyxl."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        
        wb = Workbook()
        ws = wb.active
        ws.title = "المنتجات"
        
        # Styles
        title_font = Font(bold=True, size=16, color="FFFFFF")
        title_fill = PatternFill(start_color="2D9CDB", end_color="2D9CDB", fill_type="solid")
        title_alignment = Alignment(horizontal="center", vertical="center")
        
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        data_alignment = Alignment(horizontal="right", vertical="center")
        center_alignment = Alignment(horizontal="center", vertical="center")
        
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Title
        ws.merge_cells('A1:D1')
        ws['A1'] = 'قائمة المنتجات - معرض الأخوة'
        ws['A1'].font = title_font
        ws['A1'].fill = title_fill
        ws['A1'].alignment = title_alignment
        
        ws.merge_cells('A2:D2')
        ws['A2'] = 'هاتف: 01023401887 - العنوان: البدرشين'
        ws['A2'].alignment = data_alignment
        
        # Headers
        row = 3
        headers = ["المعرف", "الاسم", "السعر", "المخزون"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = border
        
        # Products data
        for product in products:
            row += 1
            ws.cell(row=row, column=1, value=str(product.get("product_id", ""))).alignment = center_alignment
            ws.cell(row=row, column=2, value=product.get("name", "")).alignment = data_alignment
            ws.cell(row=row, column=3, value=f"{product.get('price', 0)} جنيه").alignment = center_alignment
            ws.cell(row=row, column=4, value=str(product.get("quantity", 0))).alignment = center_alignment
            
            # Add borders
            for col in range(1, 5):
                ws.cell(row=row, column=col).border = border
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 35
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        
        wb.save(path)
        
    except ImportError:
        raise Exception("لا يمكن تصدير إلى Excel. تأكد من تثبيت openpyxl أو xlsxwriter")


def _format_date(invoice: Dict[str, Any]) -> str:
    """Format invoice date."""
    date_str = invoice.get('date_formatted', invoice.get('date', ''))
    if 'T' in date_str:
        date_part, _ = date_str.split('T')
        return date_part
    return date_str


def _format_time(invoice: Dict[str, Any]) -> str:
    """Format invoice time."""
    date_str = invoice.get('date_formatted', invoice.get('date', ''))
    if 'T' in date_str:
        _, time_part = date_str.split('T')
        time_part = time_part.split('.')[0]
        if ':' in time_part:
            time_parts = time_part.split(':')
            return f"{time_parts[0]}:{time_parts[1]}"
        return time_part
    return "00:00"


def convert_excel_to_pdf(excel_path: str, pdf_path: str) -> None:
    """Convert Excel file to PDF automatically."""
    try:
        # محاولة استخدام win32com.client (Windows فقط)
        import win32com.client
        
        # تشغيل Excel
        excel_app = win32com.client.Dispatch("Excel.Application")
        excel_app.Visible = False
        excel_app.DisplayAlerts = False
        
        try:
            # فتح الملف باستخدام المسار المطلق
            workbook = excel_app.Workbooks.Open(os.path.abspath(excel_path))
            
            # تصدير إلى PDF باستخدام المسار المطلق
            workbook.ExportAsFixedFormat(
                Type=0,  # xlTypePDF
                Filename=os.path.abspath(pdf_path),
                Quality=0,  # xlQualityStandard
                IncludeDocProperties=True,
                IgnorePrintAreas=False,
                From=1,
                To=1,
                OpenAfterPublish=False
            )
            
            # إغلاق الملف والتطبيق
            workbook.Close()
            excel_app.Quit()
            
            # التحقق من وجود الملف
            if os.path.exists(pdf_path):
                # print(f"تم تحويل Excel إلى PDF بنجاح: {pdf_path}")
                return
            else:
                raise Exception("لم يتم إنشاء ملف PDF")
                
        except Exception as e:
            try:
                excel_app.Quit()
            except:
                pass
            raise e
        
    except ImportError:
        # إذا لم يكن win32com متاحاً، استخدم حل بديل
        # print("win32com غير متاح، جاري المحاولة بطريقة بديلة...")
        _convert_excel_to_pdf_alternative(excel_path, pdf_path)
    except Exception as e:
        # إذا فشل، استخدم الحل البديل
        print(f"فشل التحويل باستخدام win32com: {e}")
        _convert_excel_to_pdf_alternative(excel_path, pdf_path)


def _convert_excel_to_pdf_alternative(excel_path: str, pdf_path: str) -> None:
    """Alternative method to convert Excel to PDF."""
    try:
        # محاولة استخدام مكتبة أخرى
        import subprocess
        import sys
        
        # محاولة استخدام LibreOffice
        try:
            # print("جاري المحاولة باستخدام LibreOffice...")
            result = subprocess.run([
                "libreoffice", "--headless", "--convert-to", "pdf", 
                "--outdir", os.path.dirname(pdf_path), excel_path
            ], check=True, capture_output=True, text=True)
            
            # إعادة تسمية الملف
            base_name = os.path.splitext(os.path.basename(excel_path))[0]
            converted_path = os.path.join(os.path.dirname(pdf_path), f"{base_name}.pdf")
            
            if os.path.exists(converted_path):
                if converted_path != pdf_path:
                    import shutil
                    shutil.move(converted_path, pdf_path)
                # print(f"تم تحويل Excel إلى PDF باستخدام LibreOffice: {pdf_path}")
                return
            else:
                print("لم يتم العثور على ملف PDF محول")
                
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"فشل LibreOffice: {e}")
        
        # محاولة استخدام Microsoft Office عبر PowerShell
        try:
            # print("جاري المحاولة باستخدام PowerShell...")
            ps_script = f"""
            $excel = New-Object -ComObject Excel.Application
            $excel.Visible = $false
            $excel.DisplayAlerts = $false
            $workbook = $excel.Workbooks.Open('{os.path.abspath(excel_path)}')
            $workbook.ExportAsFixedFormat(0, '{os.path.abspath(pdf_path)}')
            $workbook.Close()
            $excel.Quit()
            """
            
            result = subprocess.run([
                "powershell", "-Command", ps_script
            ], check=True, capture_output=True, text=True)
            
            if os.path.exists(pdf_path):
                # print(f"تم تحويل Excel إلى PDF باستخدام PowerShell: {pdf_path}")
                return
                
        except Exception as e:
            print(f"فشل PowerShell: {e}")
        
        # إذا فشل كل شيء، استخدم الحل اليدوي
        _manual_conversion_guide(excel_path, pdf_path)
        
    except Exception as e:
        print(f"فشل التحويل البديل: {e}")
        _manual_conversion_guide(excel_path, pdf_path)


def _manual_conversion_guide(excel_path: str, pdf_path: str) -> None:
    """Provide manual conversion guide."""
    print(f"لم يتم العثور على أداة تحويل تلقائية.")
    print(f"الملف Excel: {excel_path}")
    print(f"الملف PDF المطلوب: {pdf_path}")
    print("\nلتحويل الملف يدوياً:")
    print("1. افتح الملف في Excel")
    print("2. اضغط Ctrl+P للطباعة")
    print("3. اختر 'Microsoft Print to PDF' كطابعة")
    print("4. احفظ الملف في الموقع المطلوب")
    
    # نسخ الملف إلى سطح المكتب مع اسم واضح
    import shutil
    try:
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        excel_copy_path = os.path.join(desktop_path, f"فاتورة_للتحويل_{os.path.basename(excel_path)}")
        shutil.copy2(excel_path, excel_copy_path)
        print(f"تم نسخ ملف Excel إلى سطح المكتب: {excel_copy_path}")
        
        # محاولة فتح الملف في Excel
        try:
            import subprocess
            subprocess.Popen([excel_copy_path], shell=True)
            print("تم فتح الملف في Excel. يرجى حفظه كـ PDF.")
        except:
            print("يرجى فتح الملف يدوياً في Excel.")
            
        # رفع استثناء لإعلام المستخدم
        raise Exception("تم إنشاء ملف Excel على سطح المكتب. يرجى فتحه في Excel وحفظه كـ PDF يدوياً.")
    except Exception as e:
        if "تم إنشاء ملف Excel" in str(e):
            raise e
        pass


def export_invoice_to_pdf_via_excel(path: str, invoice: Dict[str, Any]) -> None:
    """Export invoice to PDF via Excel conversion."""
    import tempfile
    
    # إنشاء ملف Excel مؤقت
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as temp_excel:
        temp_excel_path = temp_excel.name
    
    try:
        # تصدير إلى Excel
        export_invoice_to_excel(temp_excel_path, invoice)
        
        # تحويل إلى PDF
        convert_excel_to_pdf(temp_excel_path, path)
        
    finally:
        # حذف الملف المؤقت
        try:
            os.unlink(temp_excel_path)
        except:
            pass


def export_products_to_pdf_via_excel(path: str, products: List[Dict[str, Any]]) -> None:
    """Export products to PDF via Excel conversion."""
    import tempfile
    
    # إنشاء ملف Excel مؤقت
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as temp_excel:
        temp_excel_path = temp_excel.name
    
    try:
        # تصدير إلى Excel
        export_products_to_excel(temp_excel_path, products)
        
        # تحويل إلى PDF
        convert_excel_to_pdf(temp_excel_path, path)
        
    finally:
        # حذف الملف المؤقت
        try:
            os.unlink(temp_excel_path)
        except:
            pass
