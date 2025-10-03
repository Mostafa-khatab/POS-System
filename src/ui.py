from __future__ import annotations

"""
Arabic PySide6 UI with animated transitions and pages: Login, Dashboard, Products,
Customers, Invoices, Settings. This module focuses on UI wiring; business logic is
delegated to db.py and pdf_utils.py.
"""

from typing import List, Dict, Any
from PySide6.QtCore import Qt, QEasingCurve, QPropertyAnimation, QRect
from PySide6.QtGui import QIcon, QAction, QPixmap, QColor
from PySide6.QtWidgets import (
    QWidget,
    QStackedWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QTextEdit,
    QSpinBox,
    QDoubleSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QComboBox,
    QCompleter,
    QFileDialog,
    QMessageBox,
    QInputDialog,
    QDialog,
)


def apply_modern_style(app):
    """Apply a modern, enhanced stylesheet with better animations and gradients."""
    app.setStyleSheet(
        """
        QWidget { 
            font-family: 'Segoe UI', 'Tahoma', 'Arial'; 
            font-size: 12pt; 
            font-weight: normal;
            background-color: #FAFAFA;
        }
        QPushButton { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4A90E2, stop:1 #2D9CDB);
            color: white; 
            border: none; 
            padding: 10px 16px; 
            border-radius: 8px; 
            font-size: 11pt;
            font-weight: 600;
            min-height: 20px;
        }
        QPushButton:hover { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #5BA0F2, stop:1 #3DACEB);
        }
        QPushButton:pressed { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3A80D2, stop:1 #1D8CCB);
        }
        QPushButton:disabled { 
            background: #A0AEC0; 
            color: #718096;
        }
        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox { 
            border: 2px solid #E2E8F0; 
            border-radius: 8px; 
            padding: 8px 12px; 
            font-size: 11pt;
            background-color: white;
            selection-background-color: #4A90E2;
        }
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
            border-color: #4A90E2;
            background-color: #F7FAFC;
        }
        QHeaderView::section { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F7FAFC, stop:1 #E2E8F0);
            padding: 10px; 
            border: none; 
            border-right: 1px solid #CBD5E0;
            font-size: 11pt;
            font-weight: 700;
            color: #2D3748;
        }
        QTableWidget { 
            gridline-color: #E2E8F0; 
            font-size: 11pt;
            background-color: white;
            alternate-background-color: #F7FAFC;
            selection-background-color: #EBF8FF;
        }
        QTableWidget::item {
            padding: 8px;
            border-bottom: 1px solid #F1F5F9;
        }
        QTableWidget::item:selected {
            background-color: #EBF8FF;
            color: #2B6CB0;
        }
        .sidebar { 
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2D3748, stop:1 #4A5568);
            border-right: 3px solid #4A90E2;
        }
        .sidebar QPushButton { 
            background: transparent; 
            color: #E2E8F0; 
            text-align: right; 
            padding: 12px 20px; 
            font-size: 12pt;
            font-weight: 500;
            border-radius: 6px;
            margin: 2px;
        }
        .sidebar QPushButton:hover { 
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4A5568, stop:1 #2D3748);
            color: white;
        }
        .sidebar QPushButton:checked {
            background: #4A90E2;
            color: white;
        }
        .title { 
            color: #1A202C; 
            font-size: 20pt; 
            font-weight: 700; 
            margin: 10px 0;
        }
        .subtitle { 
            color: #4A5568; 
            font-size: 13pt;
            margin: 5px 0;
        }
        .success { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #48BB78, stop:1 #38A169);
        }
        .warning { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ED8936, stop:1 #DD6B20);
        }
        .danger { 
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F56565, stop:1 #E53E3E);
        }
        QMessageBox {
            background-color: white;
            color: #2D3748;
        }
        QScrollBar:vertical {
            background: #F7FAFC;
            width: 12px;
            border-radius: 6px;
        }
        QScrollBar::handle:vertical {
            background: #CBD5E0;
            border-radius: 6px;
            min-height: 20px;
        }
        QScrollBar::handle:vertical:hover {
            background: #A0AEC0;
        }
        """
    )


class AnimatedStack(QStackedWidget):
    """Enhanced stack with smooth slide animation between pages."""

    def __init__(self):
        super().__init__()
        self._anim = QPropertyAnimation(self, b"geometry")
        self._anim.setDuration(300)
        self._anim.setEasingCurve(QEasingCurve.OutQuart)

    def slide_to(self, index: int):
        current = self.currentIndex()
        if index == current:
            return
        
        # Smooth fade and slide effect
        old_geo: QRect = self.geometry()
        self.setCurrentIndex(index)
        
        # Enhanced animation with smooth transition
        self._anim.stop()
        start_geo = QRect(old_geo.x() - 20, old_geo.y(), old_geo.width() + 40, old_geo.height())
        self._anim.setStartValue(start_geo)
        self._anim.setEndValue(old_geo)
        self._anim.start()


class LoginPage(QWidget):
    def __init__(self, on_login):
        super().__init__()
        self.on_login = on_login
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        title = QLabel("تسجيل الدخول")
        title.setObjectName("title")
        title.setProperty("class", "title")
        pass_label = QLabel("كلمة المرور:")
        
        # إنشاء حاوية لكلمة المرور مع أيقونة الإظهار
        password_container = QWidget()
        password_layout = QHBoxLayout(password_container)
        password_layout.setContentsMargins(0, 0, 0, 0)
        
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        self.pass_edit.returnPressed.connect(self._do_login)
        self.pass_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 1px solid #ddd;
                border-radius: 6px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #007bff;
                outline: none;
            }
        """)
        
        # زر إظهار/إخفاء كلمة المرور
        self.show_password_btn = QPushButton("👁️")
        self.show_password_btn.setFixedSize(32, 32)
        self.show_password_btn.setToolTip("اضغط لإظهار كلمة المرور")
        self.show_password_btn.setStyleSheet("""
            QPushButton {
                border: 1px solid #ddd;
                border-radius: 16px;
                background-color: #f8f9fa;
                font-size: 14px;
                color: #6c757d;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #e9ecef;
                border-color: #adb5bd;
                color: #495057;
            }
            QPushButton:pressed {
                background-color: #dee2e6;
                border-color: #6c757d;
            }
        """)
        self.show_password_btn.clicked.connect(self._toggle_password_visibility)
        self.password_visible = False
        
        password_layout.addWidget(self.pass_edit)
        password_layout.addSpacing(5)
        password_layout.addWidget(self.show_password_btn)
        
        login_btn = QPushButton("دخول")
        login_btn.clicked.connect(self._do_login)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(pass_label)
        layout.addWidget(password_container)
        layout.addSpacing(10)
        layout.addWidget(login_btn)

    def _toggle_password_visibility(self):
        """تبديل إظهار/إخفاء كلمة المرور"""
        if self.password_visible:
            self.pass_edit.setEchoMode(QLineEdit.Password)
            self.show_password_btn.setText("👁️")
            self.show_password_btn.setToolTip("اضغط لإظهار كلمة المرور")
            self.password_visible = False
        else:
            self.pass_edit.setEchoMode(QLineEdit.Normal)
            self.show_password_btn.setText("🙈")
            self.show_password_btn.setToolTip("اضغط لإخفاء كلمة المرور")
            self.password_visible = True
    
    def _do_login(self):
        password = self.pass_edit.text().strip()
        
        # تحقق من وجود كلمة مرور
        if not password:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال كلمة المرور")
            return
            
        # تحقق من طول كلمة المرور (حد أقصى معقول)
        if len(password) > 100:
            QMessageBox.warning(self, "تنبيه", "كلمة المرور طويلة جداً")
            return
            
        self.on_login(password)


class DashboardPage(QWidget):
    def __init__(self, actions=None):
        super().__init__()
        self.actions = actions
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Enhanced welcome banner
        banner = QLabel("🚗 نظام إدارة محل قطع الغيار 🔧")
        banner.setAlignment(Qt.AlignCenter)
        banner.setStyleSheet("""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1, 
                stop:0 #667eea, stop:0.5 #764ba2, stop:1 #f093fb); 
            color: white; 
            padding: 25px; 
            border-radius: 15px;
            font-size: 18pt;
            font-weight: bold;
            margin: 10px;
        """)
        
        # Statistics cards container
        stats_container = QHBoxLayout()
        
        # Quick stats cards
        if self.actions:
            try:
                products_count = len(self.actions.get_products())
                customers_count = len(self.actions.get_customers())
                invoices_count = len(self.actions.list_invoices(50))
                
                stats_container.addWidget(self._create_stat_card("📦", "المنتجات", str(products_count), "#4A90E2"))
                stats_container.addWidget(self._create_stat_card("👥", "العملاء", str(customers_count), "#27AE60"))
                stats_container.addWidget(self._create_stat_card("📄", "الفواتير", str(invoices_count), "#F2994A"))
            except:
                stats_container.addWidget(self._create_stat_card("📊", "الإحصائيات", "متاحة قريباً", "#718096"))
        
        # Welcome message
        welcome = QLabel("مرحباً بك في نظام إدارة محل قطع الغيار")
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setStyleSheet("""
            color: #2D3748;
            font-size: 16pt;
            font-weight: 600;
            margin: 20px;
        """)
        
        # Quick actions
        actions_label = QLabel("الإجراءات السريعة")
        actions_label.setStyleSheet("font-size: 14pt; font-weight: bold; color: #2D3748; margin: 10px 0;")
        
        quick_actions = QHBoxLayout()
        add_product_btn = self._create_action_button("➕ إضافة منتج", "#27AE60")
        add_customer_btn = self._create_action_button("👤 إضافة عميل", "#4A90E2")
        new_invoice_btn = self._create_action_button("📄 فاتورة جديدة", "#F2994A")
        
        # ربط الأزرار بالوظائف
        if self.actions and hasattr(self.actions, 'main_window'):
            add_product_btn.clicked.connect(lambda: self._go_to_products())
            add_customer_btn.clicked.connect(lambda: self._go_to_customers())
            new_invoice_btn.clicked.connect(lambda: self._go_to_invoices())
        
        quick_actions.addWidget(add_product_btn)
        quick_actions.addWidget(add_customer_btn)
        quick_actions.addWidget(new_invoice_btn)
        
        layout.addWidget(banner)
        layout.addLayout(stats_container)
        layout.addWidget(welcome)
        layout.addWidget(actions_label)
        layout.addLayout(quick_actions)
        layout.addStretch()
    
    def _create_stat_card(self, icon, title, value, color):
        card = QLabel()
        card.setText(f"""
            <div style='text-align: center; padding: 20px;'>
                <div style='font-size: 24pt; margin-bottom: 10px;'>{icon}</div>
                <div style='font-size: 14pt; font-weight: bold; color: white; margin-bottom: 5px;'>{title}</div>
                <div style='font-size: 18pt; font-weight: bold; color: white;'>{value}</div>
            </div>
        """)
        card.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 {color}, stop:1 {self._darken_color(color)});
            border-radius: 12px;
            margin: 5px;
            min-height: 120px;
        """)
        return card
    
    def _create_action_button(self, text, color):
        btn = QPushButton(text)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}, stop:1 {self._darken_color(color)});
                color: white;
                border: none;
                padding: 15px 20px;
                border-radius: 10px;
                font-size: 12pt;
                font-weight: bold;
                min-height: 40px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {self._lighten_color(color)}, stop:1 {color});
            }}
        """)
        return btn
    
    def _darken_color(self, color):
        # Simple color darkening
        color_map = {
            "#27AE60": "#1E8449",
            "#4A90E2": "#3A7BD5", 
            "#F2994A": "#E67E22",
            "#718096": "#4A5568"
        }
        return color_map.get(color, color)
    
    def _lighten_color(self, color):
        # Simple color lightening
        color_map = {
            "#27AE60": "#2ECC71",
            "#4A90E2": "#5DADE2",
            "#F2994A": "#F39C12",
            "#718096": "#A0AEC0"
        }
        return color_map.get(color, color)
    
    def _go_to_products(self):
        """الانتقال إلى صفحة المنتجات"""
        if self.actions and hasattr(self.actions, 'main_window'):
            main_window = self.actions.main_window
            main_window.products.refresh()
            main_window.stack.slide_to(1)
    
    def _go_to_customers(self):
        """الانتقال إلى صفحة العملاء"""
        if self.actions and hasattr(self.actions, 'main_window'):
            main_window = self.actions.main_window
            main_window.customers.refresh()
            main_window.stack.slide_to(2)
    
    def _go_to_invoices(self):
        """الانتقال إلى صفحة الفواتير"""
        if self.actions and hasattr(self.actions, 'main_window'):
            main_window = self.actions.main_window
            main_window.invoices.refresh()
            main_window.stack.slide_to(3)


class ProductsPage(QWidget):
    def __init__(self, actions):
        super().__init__()
        self.actions = actions
        self.row_to_product = []
        layout = QVBoxLayout(self)
        header = QLabel("المنتجات")
        header.setProperty("class", "title")

        search_row = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("ابحث بالاسم أو كود الصنف...")
        search_btn = QPushButton("بحث")
        search_btn.clicked.connect(self.refresh)
        self.search_edit.returnPressed.connect(self.refresh)
        # بحث فوري أثناء الكتابة
        self.search_edit.textChanged.connect(self.refresh)
        add_btn = QPushButton("إضافة")
        add_btn.setProperty("class", "success")
        add_btn.clicked.connect(self._add)
        print_btn = QPushButton("طباعة المنتجات PDF")
        print_btn.setStyleSheet("background-color: #2D9CDB; color: white;")
        print_btn.clicked.connect(self._print_products)
        
        search_row.addWidget(self.search_edit)
        search_row.addWidget(search_btn)
        search_row.addWidget(add_btn)
        search_row.addWidget(print_btn)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["كود الصنف", "الاسم", "السعر", "الكمية", "صافي السعر", "صورة"]) 
        # توزيع الأعمدة لاستغلال العرض كاملاً
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)  # كود الصنف
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)  # الاسم (يأخذ المساحة المتبقية)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)  # السعر
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)  # الكمية
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)  # صافي السعر
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Fixed)  # الصورة
        
        # تعيين عرض ثابت للأعمدة المحددة
        self.table.setColumnWidth(0, 100)  # كود الصنف
        self.table.setColumnWidth(2, 120)  # السعر
        self.table.setColumnWidth(3, 100)  # الكمية
        self.table.setColumnWidth(4, 150)  # صافي السعر
        self.table.setColumnWidth(5, 250)  # الصورة
        # تعيين ارتفاع الصفوف لتناسب الصور
        self.table.verticalHeader().setDefaultSectionSize(85)
        # تمكين التعديل المضمن على النقر المزدوج للأعمدة القابلة للتعديل
        self.table.itemChanged.connect(self._on_item_changed)
        self.table.cellDoubleClicked.connect(self._open_details)

        btn_row = QHBoxLayout()
        edit_btn = QPushButton("تعديل")
        edit_btn.clicked.connect(self._edit)
        del_btn = QPushButton("حذف")
        del_btn.setProperty("class", "danger")
        del_btn.clicked.connect(self._delete)
        btn_row.addWidget(edit_btn)
        btn_row.addWidget(del_btn)

        layout.addWidget(header)
        layout.addLayout(search_row)
        layout.addWidget(self.table)
        layout.addLayout(btn_row)
        layout.setSpacing(5)  # تقليل المسافات بين العناصر

    def refresh(self):
        items = self.actions.search_products(self.search_edit.text())
        self.table.blockSignals(True)
        self.row_to_product = []
        self.table.setRowCount(0)
        for p in items:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.row_to_product.append(p)
            id_item = QTableWidgetItem(str(p.get("product_id", "")))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)

            name_item = QTableWidgetItem(p.get("name", ""))
            self.table.setItem(row, 1, name_item)

            price_item = QTableWidgetItem(str(p.get("price", "")))
            self.table.setItem(row, 2, price_item)

            qty_item = QTableWidgetItem(str(p.get("quantity", "")))
            self.table.setItem(row, 3, qty_item)

            # حساب صافي السعر (السعر × الكمية)
            price = float(p.get("price", 0))
            quantity = int(p.get("quantity", 0))
            total_price = price * quantity
            total_item = QTableWidgetItem(f"{total_price:.2f}")
            total_item.setFlags(total_item.flags() & ~Qt.ItemIsEditable)  # غير قابل للتعديل
            self.table.setItem(row, 4, total_item)
            # عرض صورة مصغرة بدلاً من مسار
            img_label = QLabel()
            img_label.setFixedSize(240, 80)
            img_label.setAlignment(Qt.AlignCenter)
            img_label.setStyleSheet("border: 1px solid #E2E8F0; border-radius: 4px; background-color: #F7FAFC;")
            img_label.setCursor(Qt.PointingHandCursor)
            img_label.mousePressEvent = lambda event, product_id=p.get("product_id"): self._change_product_image(product_id)
            
            img_path = p.get("image_path", "")
            if img_path:
                pm = QPixmap(img_path)
                if not pm.isNull():
                    img_label.setPixmap(pm.scaled(230, 75, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                else:
                    img_label.setText("خطأ في تحميل الصورة\nانقر لتغييرها")
                    img_label.setStyleSheet("color: #E53E3E; font-size: 8pt; font-weight: bold; border: 1px solid #E2E8F0; border-radius: 4px; background-color: #F7FAFC;")
                    img_label.setCursor(Qt.PointingHandCursor)
            else:
                img_label.setText("لا توجد صورة\nانقر لإضافة واحدة")
                img_label.setStyleSheet("color: #999; font-size: 8pt; font-style: italic; border: 1px solid #E2E8F0; border-radius: 4px; background-color: #F7FAFC;")
                img_label.setCursor(Qt.PointingHandCursor)
            
            self.table.setCellWidget(row, 5, img_label)
        self.table.blockSignals(False)

    def _add(self):
        name, price, qty, desc, img_path = self._collect_product_inputs_with_image()
        if name:
            result = self.actions.add_product(name, price, qty, img_path or None)
            if result:
                QMessageBox.information(self, "تم", "تم إضافة المنتج بنجاح")
                self.refresh()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في إضافة المنتج. قد يكون الاسم موجود بالفعل.")

    def _edit(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار منتج للتعديل")
            return
        pid = int(self.table.item(row, 0).text())
        name, price, qty, desc, img_path = self._collect_product_inputs_with_image(
            self.table.item(row, 1).text(), float(self.table.item(row, 2).text()), int(self.table.item(row, 3).text()), "", ""
        )
        if name:
            # حساب صافي السعر الجديد للوصف
            new_desc = f"صافي السعر: {price * qty:.2f} جنيه"
            self.actions.update_product(pid, {"name": name, "price": price, "quantity": qty, "image_path": img_path or ""})
            self.refresh()

    def _delete(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار منتج للحذف")
            return
            
        # الحصول على اسم المنتج للتأكيد
        product_name = self.table.item(row, 1).text()
        
        # تأكيد الحذف
        reply = QMessageBox.question(
            self, 
            "تأكيد الحذف", 
            f"هل أنت متأكد من حذف المنتج:\n{product_name}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            pid = int(self.table.item(row, 0).text())
            success = self.actions.delete_product(pid)
            if success:
                QMessageBox.information(self, "تم", "تم حذف المنتج بنجاح")
                self.refresh()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في حذف المنتج")

    def _collect_product_inputs_with_image(self, name="", price=0.0, qty=0, desc="", img=""):
        # Simple sequential dialogs to gather product data including image path
        n, ok = QInputDialog.getText(self, "اسم المنتج", "أدخل الاسم:", text=name)
        if not ok:
            return None, None, None, None, None
        
        # تحقق من اسم المنتج
        n = n.strip()
        if not n:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم صحيح للمنتج")
            return None, None, None, None, None
            
        # تحقق من طول اسم المنتج
        if len(n) > 200:
            QMessageBox.warning(self, "تنبيه", "اسم المنتج طويل جداً (أقل من 200 حرف)")
            return None, None, None, None, None
            
        p, ok = QInputDialog.getDouble(self, "سعر المنتج", "أدخل السعر:", float(price), 0.01, 1e9, 2)
        if not ok:
            return None, None, None, None, None
            
        # تحقق من السعر
        if p <= 0:
            QMessageBox.warning(self, "تنبيه", "يجب أن يكون السعر أكبر من صفر")
            return None, None, None, None, None
            
        q, ok = QInputDialog.getInt(self, "الكمية", "أدخل الكمية:", int(qty), 1, 1_000_000)
        if not ok:
            return None, None, None, None, None
            
        # تحقق من الكمية
        if q <= 0:
            QMessageBox.warning(self, "تنبيه", "يجب أن تكون الكمية أكبر من صفر")
            return None, None, None, None, None
            
        # إزالة طلب الوصف - سيتم استخدام وصف افتراضي
        d = f"صافي السعر: {float(p) * int(q):.2f} جنيه"
        path, _ = QFileDialog.getOpenFileName(self, "اختر صورة المنتج (اختياري)", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        return n, p, q, d, (path or None)

    def _on_item_changed(self, item: QTableWidgetItem):
        # حفظ التعديل مباشرة عند النقر المزدوج وتغيير الخلية
        if not item or item is None:
            return
        
        # تجنب التحديث المتكرر
        if hasattr(self, '_updating_item') and self._updating_item:
            return
            
        row = item.row()
        col = item.column()
        if col == 0:
            return  # المعرف غير قابل للتعديل
        pid_item = self.table.item(row, 0)
        if pid_item is None:
            return
        try:
            pid = int(pid_item.text())
        except Exception:
            return
        field_map = {1: "name", 2: "price", 3: "quantity", 4: "image_path"}
        field = field_map.get(col)
        if not field:
            return
        value_text = item.text()
        try:
            if field == "price":
                value = float(value_text)
                if value <= 0:
                    QMessageBox.warning(self, "خطأ", "السعر يجب أن يكون أكبر من صفر")
                    self.refresh()
                    return
            elif field == "quantity":
                value = int(value_text)
                if value <= 0:
                    QMessageBox.warning(self, "خطأ", "الكمية يجب أن تكون أكبر من صفر")
                    self.refresh()
                    return
            else:
                value = value_text
        except Exception:
            # إعادة تحميل القيمة القديمة عند فشل التحويل
            self.refresh()
            return
        
        # الحصول على المنتج الحالي من قاعدة البيانات
        current_product = self.actions.get_product_by_id(pid)
        if not current_product:
            self.refresh()
            return
        
        # إنشاء قاموس التحديث مع الحفاظ على القيم الموجودة
        update_fields = {
            "name": current_product.get("name", ""),
            "price": current_product.get("price", 0.0),
            "quantity": current_product.get("quantity", 0),
            "image_path": current_product.get("image_path", "")
        }
        
        # تحديث الحقل المطلوب فقط
        update_fields[field] = value
        
        # إذا تم تغيير السعر أو الكمية، تحديث صافي السعر والوصف
        if field in ["price", "quantity"]:
            new_total = update_fields["price"] * update_fields["quantity"]
            
            # تحديث صافي السعر في الجدول
            total_item = QTableWidgetItem(f"{new_total:.2f}")
            total_item.setFlags(total_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 4, total_item)
        
        # تحديث المنتج في قاعدة البيانات
        try:
            self._updating_item = True
            self.actions.update_product(pid, update_fields)
        finally:
            self._updating_item = False

    def _pick_image_for_new(self):
        path, _ = QFileDialog.getOpenFileName(self, "اختر صورة المنتج", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self._new_image_path = path

    def _open_details(self, row: int, col: int):
        if row < 0 or row >= len(self.row_to_product):
            return
        product = self.row_to_product[row]
        dlg = ProductDetailsDialog(product)
        dlg.exec()

    def _print_products(self):
        try:
            path = self.actions.export_products_pdf_via_excel()
            QMessageBox.information(self, "تم", f"تم طباعة قائمة المنتجات بالعربية:\n{path}")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في طباعة المنتجات: {str(e)}")

    def _change_product_image(self, product_id: int):
        """تغيير صورة المنتج عند النقر على حقل الصورة."""
        try:
            # فتح مربع حوار لاختيار الصورة
            file_path, _ = QFileDialog.getOpenFileName(
                self, 
                "اختر صورة جديدة للمنتج", 
                "", 
                "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
            )
            
            if file_path:
                # الحصول على بيانات المنتج الحالية
                current_product = self.actions.get_product_by_id(product_id)
                if not current_product:
                    QMessageBox.warning(self, "خطأ", "لم يتم العثور على المنتج")
                    return
                
                # تحديث صورة المنتج
                update_fields = {
                    "name": current_product.get("name", ""),
                    "price": current_product.get("price", 0.0),
                    "quantity": current_product.get("quantity", 0),
                    "image_path": file_path
                }
                
                # حفظ التحديث
                success = self.actions.update_product(product_id, update_fields)
                if success:
                    QMessageBox.information(self, "تم", "تم تحديث صورة المنتج بنجاح")
                    self.refresh()  # إعادة تحميل الجدول
                else:
                    QMessageBox.warning(self, "خطأ", "فشل في تحديث صورة المنتج")
                    
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"حدث خطأ أثناء تغيير الصورة: {str(e)}")



class CustomersPage(QWidget):
    def __init__(self, actions):
        super().__init__()
        self.actions = actions
        self.row_to_customer_id = []
        layout = QVBoxLayout(self)
        header = QLabel("العملاء")
        header.setProperty("class", "title")

        search_row = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("ابحث بالاسم أو الهاتف أو العنوان...")
        search_btn = QPushButton("بحث")
        search_btn.clicked.connect(self.refresh)
        self.search_edit.returnPressed.connect(self.refresh)
        # بحث فوري أثناء الكتابة
        self.search_edit.textChanged.connect(self.refresh)
        add_btn = QPushButton("إضافة")
        add_btn.setProperty("class", "success")
        add_btn.clicked.connect(self._add)
        invoices_btn = QPushButton("فواتير العميل")
        invoices_btn.clicked.connect(self._show_customer_invoices)
        search_row.addWidget(self.search_edit)
        search_row.addWidget(search_btn)
        search_row.addWidget(add_btn)
        search_row.addWidget(invoices_btn)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["الاسم", "الهاتف", "العنوان", "الديون"]) 
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.itemChanged.connect(self._on_item_changed)
        
        # تمكين التعديل المباشر للجدول
        self.table.setEditTriggers(QTableWidget.DoubleClicked)

        btn_row = QHBoxLayout()
        edit_btn = QPushButton("تعديل")
        edit_btn.clicked.connect(self._edit)
        del_btn = QPushButton("حذف")
        del_btn.setProperty("class", "danger")
        del_btn.clicked.connect(self._delete)
        btn_row.addWidget(edit_btn)
        btn_row.addWidget(del_btn)

        layout.addWidget(header)
        layout.addLayout(search_row)
        layout.addWidget(self.table)
        layout.addLayout(btn_row)

    def refresh(self):
        items = self.actions.search_customers(self.search_edit.text())
        self.table.blockSignals(True)
        self.row_to_customer_id = []
        self.table.setRowCount(0)
        for c in items:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.row_to_customer_id.append(c.get("_id"))
            self.table.setItem(row, 0, QTableWidgetItem(c.get("name", "")))
            self.table.setItem(row, 1, QTableWidgetItem(c.get("phone", "")))
            self.table.setItem(row, 2, QTableWidgetItem(c.get("address", "")))
            
            # حساب الديون بناءً على المبالغ المتبقية
            customer_name = c.get("name", "")
            invoices = self.actions.get_customer_invoices(customer_name)
            total_debt = sum(float(inv.get("remaining_amount", inv.get("total", 0))) for inv in invoices)
            debt_item = QTableWidgetItem(f"{total_debt:.2f}")
            debt_item.setFlags(debt_item.flags() & ~Qt.ItemIsEditable)  # منع تعديل عمود الديون
            self.table.setItem(row, 3, debt_item)
        self.table.blockSignals(False)

    def _add(self):
        name, phone, address, debt = self._collect_customer_inputs()
        if name:
            result = self.actions.add_customer(name, phone, address, debt)
            if result:
                QMessageBox.information(self, "تم", "تم إضافة العميل بنجاح")
                self.refresh()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في إضافة العميل. قد يكون الاسم موجود بالفعل.")

    def _edit(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار عميل للتعديل")
            return
        current_name = self.table.item(row, 0).text()
        current_phone = self.table.item(row, 1).text()
        current_address = self.table.item(row, 2).text()
        current_debt = float(self.table.item(row, 3).text())
        
        name, phone, address, debt = self._collect_customer_inputs(current_name, current_phone, current_address, current_debt)
        if name:
            # إذا تغير الاسم، نحتاج لحذف العميل القديم وإضافة عميل جديد
            if name != current_name:
                # حذف العميل القديم
                delete_success = self.actions.delete_customer(current_name)
                if delete_success:
                    # إضافة العميل بالاسم الجديد
                    add_success = self.actions.add_customer(name, phone, address, debt)
                    if add_success:
                        QMessageBox.information(self, "نجح", "تم تحديث اسم العميل بنجاح")
                        self.refresh()
                    else:
                        # إذا فشلت الإضافة، أعد إضافة العميل القديم
                        self.actions.add_customer(current_name, current_phone, current_address, current_debt)
                        QMessageBox.warning(self, "خطأ", "فشل في تحديث اسم العميل")
                else:
                    QMessageBox.warning(self, "خطأ", "فشل في تحديث اسم العميل")
            else:
                # إذا لم يتغير الاسم، فقط حدث البيانات الأخرى
                success = self.actions.update_customer(current_name, {"phone": phone, "address": address, "current_debt": debt})
                if success:
                    self.refresh()
                else:
                    QMessageBox.warning(self, "خطأ", "فشل في تحديث بيانات العميل")

    def _delete(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار عميل للحذف")
            return
        if row >= len(self.row_to_customer_id):
            return
            
        customer_name = self.table.item(row, 0).text()
        
        # تحقق من وجود فواتير للعميل
        customer_invoices = self.actions.get_customer_invoices(customer_name)
        if customer_invoices:
            unpaid_invoices = [inv for inv in customer_invoices if not inv.get('paid', False)]
            if unpaid_invoices:
                QMessageBox.warning(
                    self, 
                    "تحذير", 
                    f"لا يمكن حذف العميل '{customer_name}'\n"
                    f"يوجد {len(unpaid_invoices)} فاتورة غير مدفوعة.\n"
                    "يرجى دفع أو حذف الفواتير أولاً."
                )
                return
        
        # تأكيد الحذف
        reply = QMessageBox.question(
            self, 
            "تأكيد الحذف", 
            f"هل أنت متأكد من حذف العميل:\n{customer_name}?\n\n"
            "سيتم حذف جميع الفواتير المدفوعة المرتبطة به.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success = self.actions.delete_customer(customer_name)
            if success:
                QMessageBox.information(self, "تم", "تم حذف العميل بنجاح")
                self.refresh()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في حذف العميل")

    def _collect_customer_inputs(self, name="", phone="", address="", debt=0.0):
        n, ok = QInputDialog.getText(self, "اسم العميل", "أدخل الاسم:", text=name)
        if not ok:
            return None, None, None, None
            
        # تحقق من اسم العميل
        n = n.strip()
        if not n:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم صحيح للعميل")
            return None, None, None, None
            
        # تحقق من طول اسم العميل
        if len(n) > 100:
            QMessageBox.warning(self, "تنبيه", "اسم العميل طويل جداً (أقل من 100 حرف)")
            return None, None, None, None
            
        p, ok = QInputDialog.getText(self, "هاتف العميل", "أدخل الهاتف:", text=phone)
        if not ok:
            return None, None, None, None
            
        a, ok = QInputDialog.getMultiLineText(self, "العنوان", "أدخل العنوان:", text=address)
        if not ok:
            return None, None, None, None
            
        # الديون تُحسب تلقائياً من الفواتير ولا تُعدل يدوياً
        d = debt  # الاحتفاظ بالقيمة الحالية
        return n, p, a, d

    def _on_item_changed(self, item: QTableWidgetItem):
        # حفظ التعديل مباشرة
        if not item or item is None:
            return
        
        # تجنب التحديث المتكرر
        if hasattr(self, '_updating_customer_item') and self._updating_customer_item:
            return
            
        row = item.row()
        col = item.column()
        if row >= len(self.row_to_customer_id):
            return
        
        # منع تعديل عمود الديون (العمود رقم 3)
        if col == 3:
            QMessageBox.warning(self, "تنبيه", "لا يمكن تعديل الديون يدوياً. الديون تتحدث تلقائياً بناءً على الفواتير والمدفوعات")
            self.refresh()
            return
            
        # التحقق من وجود العنصر قبل الحصول على النص
        name_item = self.table.item(row, 0)
        if not name_item:
            self.refresh()
            return
        customer_name = name_item.text()  # الحصول على اسم العميل من العمود الأول
        field_map = {0: "name", 1: "phone", 2: "address"}
        field = field_map.get(col)
        if field is None:
            return
        
        value_text = item.text().strip()
        if not value_text and field == "name":
            QMessageBox.warning(self, "تنبيه", "اسم العميل لا يمكن أن يكون فارغاً")
            self.refresh()
            return
        
        try:
            # إذا كان التعديل على الاسم، نحتاج معالجة خاصة
            if field == "name" and value_text != customer_name:
                # التحقق من عدم وجود عميل بنفس الاسم الجديد
                existing_customers = self.actions.search_customers(value_text)
                if any(c.get("name", "").strip() == value_text for c in existing_customers):
                    QMessageBox.warning(self, "تنبيه", "يوجد عميل آخر بهذا الاسم بالفعل")
                    self.refresh()
                    return
                
                # حذف العميل القديم وإضافة عميل جديد بالاسم المحدث
                current_customer = self.actions.get_customer_by_name(customer_name)
                if current_customer:
                    delete_success = self.actions.delete_customer(customer_name)
                    if delete_success:
                        add_success = self.actions.add_customer(
                            value_text,
                            current_customer.get("phone", ""),
                            current_customer.get("address", ""),
                            current_customer.get("current_debt", 0)
                        )
                        if not add_success:
                            # إذا فشلت الإضافة، أعد إضافة العميل القديم
                            self.actions.add_customer(
                                customer_name,
                                current_customer.get("phone", ""),
                                current_customer.get("address", ""),
                                current_customer.get("current_debt", 0)
                            )
                            QMessageBox.warning(self, "خطأ", "فشل في تحديث اسم العميل")
                    else:
                        QMessageBox.warning(self, "خطأ", "فشل في تحديث اسم العميل")
            else:
                # تحديث الحقول الأخرى (الهاتف والعنوان)
                try:
                    self._updating_customer_item = True
                    success = self.actions.update_customer(customer_name, {field: value_text})
                    if not success:
                        QMessageBox.warning(self, "خطأ", "فشل في تحديث بيانات العميل")
                finally:
                    self._updating_customer_item = False
            
            self.refresh()
            
        except Exception as e:
            print(f"خطأ في تحديث العميل: {str(e)}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, "خطأ", f"حدث خطأ أثناء التحديث: {str(e)}")
            self.refresh()

    def _show_customer_invoices(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.row_to_customer_id):
            QMessageBox.warning(self, "تنبيه", "اختر عميلاً أولاً")
            return
        
        # Get customer name from table
        customer_name = self.table.item(row, 0).text()
        invoices = self.actions.get_customer_invoices(customer_name)
        
        if not invoices:
            QMessageBox.information(self, "معلومات", f"لا توجد فواتير للعميل {customer_name}")
            return
        
        # Show customer invoices dialog
        dlg = CustomerInvoicesDialog(customer_name, invoices, self.actions)
        dlg.exec()


class InvoicesPage(QWidget):
    def __init__(self, actions):
        super().__init__()
        self.actions = actions
        layout = QVBoxLayout(self)
        header = QLabel("الفواتير")
        header.setProperty("class", "title")

        # Controls simplified + live customer and product filters
        controls = QHBoxLayout()
        self.customer_box = QLineEdit(); self.customer_box.setPlaceholderText("اسم العميل")
        self.customer_box.textChanged.connect(self._filter_customers)
        self.customer_box.returnPressed.connect(self._add_item)
        
        # إعداد نظام الاقتراحات للعملاء
        self.customer_completer = QCompleter()
        self.customer_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.customer_completer.setFilterMode(Qt.MatchContains)
        self.customer_box.setCompleter(self.customer_completer)
        
        # تحديث قائمة العملاء عند بدء التطبيق
        self._update_customer_suggestions()

        self.product_name_edit = QLineEdit(); self.product_name_edit.setPlaceholderText("اسم المنتج")
        self.product_name_edit.textChanged.connect(self._filter_products)
        self.product_name_edit.returnPressed.connect(self._add_item)
        
        # إعداد نظام الاقتراحات للمنتجات
        self.product_completer = QCompleter()
        self.product_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.product_completer.setFilterMode(Qt.MatchContains)
        self.product_name_edit.setCompleter(self.product_completer)
        
        # تحديث قائمة المنتجات عند بدء التطبيق
        self._update_product_suggestions()

        self.product_qty_edit = QLineEdit(); self.product_qty_edit.setPlaceholderText("الكمية")
        self.product_qty_edit.returnPressed.connect(self._add_item)
        add_item_btn = QPushButton("إضافة صنف"); add_item_btn.clicked.connect(self._add_item)
        create_btn = QPushButton("إنشاء فاتورة"); create_btn.setProperty("class", "success"); create_btn.clicked.connect(self._create_invoice)
        controls.addWidget(self.customer_box)
        controls.addWidget(self.product_name_edit)
        controls.addWidget(self.product_qty_edit)
        controls.addWidget(add_item_btn)
        controls.addWidget(create_btn)

        # Items table for new invoice
        self.items: List[Dict[str, Any]] = []
        self.items_table = QTableWidget(0, 4)
        self.items_table.setHorizontalHeaderLabels(["المعرف", "الاسم", "الكمية", "السعر"])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Invoices list
        self.table = QTableWidget(0, 11)
        self.table.setHorizontalHeaderLabels(["الرقم", "التاريخ", "الوقت", "العميل", "تفاصيل الدفع", "الحالة", "عرض", "دفع", "تعديل", "حذف", "PDF"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setRowHeight(0, 50)  # تحديد ارتفاع الصفوف
        self.table.verticalHeader().setDefaultSectionSize(50)

        layout.addWidget(header)
        layout.addLayout(controls)
        layout.addWidget(self.items_table)
        layout.addWidget(self.table)

    def refresh(self):
        invoices = self.actions.list_invoices()
        self.table.setRowCount(0)
        for inv in invoices:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(inv.get("invoice_id"))))
            
            # فصل التاريخ والوقت في أعمدة منفصلة
            date_str = inv.get("date_formatted", inv.get("date", ""))
            if 'T' in date_str:
                date_part, time_part = date_str.split('T')
                time_part = time_part.split('.')[0]
                if ':' in time_part:
                    time_parts = time_part.split(':')
                    time_part = f"{time_parts[0]}:{time_parts[1]}"  # إزالة الثواني
            else:
                # إذا لم يكن هناك T، افصل التاريخ والوقت من المسافة
                if ' ' in date_str:
                    date_part, time_part = date_str.split(' ', 1)
                    if ':' in time_part:
                        time_parts = time_part.split(':')
                        time_part = f"{time_parts[0]}:{time_parts[1]}"  # إزالة الثواني
                else:
                    date_part = date_str
                    time_part = "00:00"
            
            self.table.setItem(row, 1, QTableWidgetItem(date_part))  # التاريخ
            self.table.setItem(row, 2, QTableWidgetItem(time_part))  # الوقت
            self.table.setItem(row, 3, QTableWidgetItem(inv.get("customer_name", "")))  # العميل
            # عرض تفاصيل الدفع في عمود الإجمالي
            total = inv.get('total', 0)
            paid_amount = inv.get('paid_amount', 0)
            remaining_amount = inv.get('remaining_amount', total)
            
            if paid_amount > 0:
                payment_info = f"إجمالي: {total:.2f}\nمدفوع: {paid_amount:.2f}\nمتبقي: {remaining_amount:.2f}"
            else:
                payment_info = f"إجمالي: {total:.2f}\nغير مدفوع"
            
            self.table.setItem(row, 4, QTableWidgetItem(payment_info))  # تفاصيل الدفع
            
            # حالة الدفع كزر ملون وقابل للنقر
            paid_status = "مدفوعة" if inv.get("paid", False) else "غير مدفوعة"
            
            # إنشاء حاوية للزر مع تنسيق مركزي
            status_widget = QWidget()
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(2, 2, 2, 2)
            status_layout.setAlignment(Qt.AlignCenter)
            
            status_btn = QPushButton(paid_status)
            status_btn.setFixedSize(90, 35)  # حجم أصغر قليلاً
            
            if inv.get("paid", False):
                # أخضر للفواتير المدفوعة
                status_btn.setStyleSheet("background-color: #228B22; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            else:
                # أحمر للفواتير غير المدفوعة
                status_btn.setStyleSheet("background-color: #DC143C; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            
            # جعل الزر قابل للنقر لتغيير حالة الدفع
            status_btn.clicked.connect(lambda _=False, x=inv: self._toggle_payment_status(x))
            status_layout.addWidget(status_btn)
            self.table.setCellWidget(row, 5, status_widget)
            
            # زر عرض الفاتورة
            view_widget = QWidget()
            view_layout = QHBoxLayout(view_widget)
            view_layout.setContentsMargins(2, 2, 2, 2)
            view_layout.setAlignment(Qt.AlignCenter)
            
            view_btn = QPushButton("عرض الفاتورة")
            view_btn.setStyleSheet("background-color: #27AE60; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            view_btn.setFixedSize(90, 35)
            view_btn.clicked.connect(lambda _=False, x=inv: self._view_invoice(x))
            view_layout.addWidget(view_btn)
            self.table.setCellWidget(row, 6, view_widget)
            
            # زر دفع الفاتورة
            payment_widget = QWidget()
            payment_layout = QHBoxLayout(payment_widget)
            payment_layout.setContentsMargins(2, 2, 2, 2)
            payment_layout.setAlignment(Qt.AlignCenter)
            
            payment_btn = QPushButton("دفع")
            payment_btn.setStyleSheet("background-color: #9B59B6; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            payment_btn.setFixedSize(70, 35)
            payment_btn.clicked.connect(lambda _=False, x=inv: self._payment_invoice(x))
            payment_layout.addWidget(payment_btn)
            self.table.setCellWidget(row, 7, payment_widget)
            
            # زر تعديل الفاتورة
            edit_widget = QWidget()
            edit_layout = QHBoxLayout(edit_widget)
            edit_layout.setContentsMargins(2, 2, 2, 2)
            edit_layout.setAlignment(Qt.AlignCenter)
            
            edit_btn = QPushButton("تعديل")
            edit_btn.setStyleSheet("background-color: #F39C12; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            edit_btn.setFixedSize(70, 35)
            edit_btn.clicked.connect(lambda _=False, x=inv: self._edit_invoice(x))
            edit_layout.addWidget(edit_btn)
            self.table.setCellWidget(row, 8, edit_widget)
            
            # زر حذف الفاتورة
            delete_widget = QWidget()
            delete_layout = QHBoxLayout(delete_widget)
            delete_layout.setContentsMargins(2, 2, 2, 2)
            delete_layout.setAlignment(Qt.AlignCenter)
            
            delete_btn = QPushButton("حذف")
            delete_btn.setStyleSheet("background-color: #E74C3C; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            delete_btn.setFixedSize(70, 35)
            delete_btn.clicked.connect(lambda _=False, x=inv: self._delete_invoice(x))
            delete_layout.addWidget(delete_btn)
            self.table.setCellWidget(row, 9, delete_widget)
            
            # زر التصدير PDF
            pdf_widget = QWidget()
            pdf_layout = QHBoxLayout(pdf_widget)
            pdf_layout.setContentsMargins(2, 2, 2, 2)
            pdf_layout.setAlignment(Qt.AlignCenter)
            
            pdf_btn = QPushButton("تصدير PDF")
            pdf_btn.setStyleSheet("background-color: #2D9CDB; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; border: none;")
            pdf_btn.setFixedSize(90, 35)
            pdf_btn.clicked.connect(lambda _=False, x=inv: self._export_pdf_via_excel(x))
            pdf_layout.addWidget(pdf_btn)
            self.table.setCellWidget(row, 10, pdf_widget)

    def _add_item(self):
        try:
            qty = int(self.product_qty_edit.text())
            if qty <= 0:
                QMessageBox.warning(self, "تنبيه", "الكمية يجب أن تكون أكبر من صفر")
                return
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "المدخلات غير صحيحة")
            return
        name = self.product_name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "تنبيه", "أدخل اسم المنتج")
            return
        results = self.actions.search_products(name)
        product = None
        for r in results:
            if r.get("name", "").strip() == name:
                product = r
                break
        if not product and results:
            product = results[0]
        if not product:
            QMessageBox.warning(self, "تنبيه", "المنتج غير موجود")
            return
        
        # التحقق من الكمية المتاحة في المخزن
        available_qty = product.get("quantity", 0)
        
        # حساب الكمية المطلوبة إجمالياً (الكمية الحالية + الكمية المضافة مسبقاً في الفاتورة)
        current_qty_in_invoice = 0
        for item in self.items:
            if item.get("product_id") == product["product_id"]:
                current_qty_in_invoice += item.get("qty", 0)
        
        total_requested_qty = current_qty_in_invoice + qty
        
        if total_requested_qty > available_qty:
            if available_qty == 0:
                QMessageBox.warning(
                    self, 
                    "تنبيه - نفد المخزون", 
                    f"عذراً، المنتج '{product['name']}' غير متوفر في المخزن.\n\n"
                    f"الكمية المتاحة: {available_qty} قطعة"
                )
                # لا تتوفر أي كمية، نخرج بدون إضافة
                return
            else:
                remaining_qty = available_qty - current_qty_in_invoice
                if remaining_qty <= 0:
                    QMessageBox.warning(
                        self, 
                        "تنبيه - تم إضافة كامل المخزون", 
                        f"تم إضافة كامل الكمية المتاحة من المنتج '{product['name']}' للفاتورة.\n\n"
                        f"الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                        f"الكمية المضافة مسبقاً في الفاتورة: {current_qty_in_invoice} قطعة\n"
                        f"لا يمكن إضافة المزيد."
                    )
                    # لا يوجد المزيد لإضافته
                    return
                else:
                    reply = QMessageBox.question(
                        self,
                        "تنبيه - كمية غير كافية",
                        f"الكمية المطلوبة ({qty} قطعة) أكبر من المتاح في المخزن.\n\n"
                        f"تفاصيل المنتج '{product['name']}':\n"
                        f"• الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                        f"• الكمية المضافة مسبقاً في الفاتورة: {current_qty_in_invoice} قطعة\n"
                        f"• الكمية المتبقية المتاحة: {remaining_qty} قطعة\n\n"
                        f"هل تريد إضافة الكمية المتاحة فقط ({remaining_qty} قطعة)؟",
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.No
                    )
                    if reply == QMessageBox.Yes:
                        qty = remaining_qty
                    else:
                        # المستخدم رفض، لا نضيف
                        return
        
        pid = product["product_id"]
        self.items.append({"product_id": pid, "name": product["name"], "qty": qty, "price": product["price"]})
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)
        self.items_table.setItem(row, 0, QTableWidgetItem(str(pid)))
        self.items_table.setItem(row, 1, QTableWidgetItem(product["name"]))
        self.items_table.setItem(row, 2, QTableWidgetItem(str(qty)))
        self.items_table.setItem(row, 3, QTableWidgetItem(str(product["price"])))
        self.product_name_edit.clear(); self.product_qty_edit.clear()

    def _create_invoice(self):
        if not self.customer_box.text() or not self.items:
            QMessageBox.warning(self, "تنبيه", "أكمل بيانات الفاتورة")
            return
        
        customer_name = self.customer_box.text().strip()
        
        # تحقق من طول اسم العميل
        if len(customer_name) > 100:
            QMessageBox.warning(self, "تنبيه", "اسم العميل طويل جداً")
            return
        
        # التحقق من وجود العميل
        existing_customer = self.actions.get_customer_by_name(customer_name)
        if not existing_customer:
            # عرض نافذة إدخال بيانات العميل الجديد
            dialog = NewCustomerDialog(customer_name, self.actions)
            if dialog.exec() != QDialog.Accepted:
                return
            # تحديث اسم العميل من النافذة
            customer_name = dialog.name_edit.text().strip()
        
        inv_id = self.actions.create_invoice(customer_name, self.items)
        self.items.clear(); self.items_table.setRowCount(0)
        QMessageBox.information(self, "تم", f"تم إنشاء الفاتورة رقم {inv_id}")
        self.refresh()

    def _filter_customers(self, text: str):
        # تحديث الاقتراحات بناءً على النص المكتوب
        matches = self.actions.search_customers(text)
        customer_names = [c.get("name", "") for c in matches]
        
        # تحديث قائمة الاقتراحات
        from PySide6.QtCore import QStringListModel
        model = QStringListModel(customer_names)
        self.customer_completer.setModel(model)
    
    def _update_customer_suggestions(self):
        """تحديث قائمة اقتراحات العملاء."""
        try:
            # الحصول على جميع العملاء
            all_customers = self.actions.search_customers("")
            customer_names = [c.get("name", "") for c in all_customers]
            
            # تحديث قائمة الاقتراحات
            from PySide6.QtCore import QStringListModel
            model = QStringListModel(customer_names)
            self.customer_completer.setModel(model)
        except Exception as e:
            print(f"خطأ في تحديث اقتراحات العملاء: {e}")


    def _filter_products(self, text: str):
        # تحديث الاقتراحات بناءً على النص المكتوب
        results = self.actions.search_products(text)
        product_names = [r.get("name", "") for r in results]
        
        # تحديث قائمة الاقتراحات
        from PySide6.QtCore import QStringListModel
        model = QStringListModel(product_names)
        self.product_completer.setModel(model)
    
    def _update_product_suggestions(self):
        """تحديث قائمة اقتراحات المنتجات."""
        try:
            # الحصول على جميع المنتجات
            all_products = self.actions.search_products("")
            product_names = [p.get("name", "") for p in all_products]
            
            # تحديث قائمة الاقتراحات
            from PySide6.QtCore import QStringListModel
            model = QStringListModel(product_names)
            self.product_completer.setModel(model)
        except Exception as e:
            print(f"خطأ في تحديث اقتراحات المنتجات: {e}")


    def _view_invoice(self, invoice):
        dlg = InvoiceDetailsDialog(invoice, self.actions)
        dlg.exec()


    def _export_pdf_via_excel(self, invoice):
        try:
            path = self.actions.export_pdf_via_excel(invoice)
            QMessageBox.information(self, "تم", f"تم طباعة الفاتورة بالعربية:\n{path}")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في طباعة الفاتورة: {str(e)}")

    def _edit_invoice(self, invoice):
        """تعديل الفاتورة"""
        try:
            dialog = EditInvoiceDialog(invoice, self.actions)
            if dialog.exec() == QDialog.Accepted:
                self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في تعديل الفاتورة: {str(e)}")

    def _payment_invoice(self, invoice):
        """دفع فاتورة"""
        try:
            dialog = PaymentDialog(invoice, self.actions)
            if dialog.exec() == QDialog.Accepted:
                self.refresh()
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في فتح نافذة الدفع: {str(e)}")

    def _delete_invoice(self, invoice):
        """حذف الفاتورة"""
        try:
            invoice_id = invoice.get("invoice_id")
            customer_name = invoice.get("customer_name", "")
            total = invoice.get("total", 0)
            
            reply = QMessageBox.question(
                self, 
                "تأكيد الحذف", 
                f"هل أنت متأكد من حذف الفاتورة رقم {invoice_id} للعميل {customer_name} بقيمة {total:.2f} جنيه؟\n\nسيتم استرداد الكميات للمنتجات.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success = self.actions.delete_invoice(invoice_id)
                if success:
                    QMessageBox.information(self, "تم", "تم حذف الفاتورة بنجاح")
                    self.refresh()
                else:
                    QMessageBox.warning(self, "خطأ", "فشل في حذف الفاتورة")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في حذف الفاتورة: {str(e)}")

    def _toggle_payment_status(self, invoice):
        """تغيير حالة دفع الفاتورة"""
        try:
            invoice_id = invoice.get("invoice_id")
            current_status = invoice.get("paid", False)
            new_status = not current_status
            
            # تحديث حالة الدفع في قاعدة البيانات
            success = self.actions.update_invoice_payment_status(invoice_id, new_status)
            
            if success:
                status_text = "مدفوعة" if new_status else "غير مدفوعة"
                QMessageBox.information(self, "تم", f"تم تحديث حالة الفاتورة إلى: {status_text}")
                self.refresh()  # تحديث الجدول
            else:
                QMessageBox.warning(self, "خطأ", "فشل في تحديث حالة الدفع")
                
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في تحديث حالة الدفع: {str(e)}")


class EditInvoiceDialog(QDialog):
    """نافذة تعديل الفاتورة"""
    def __init__(self, invoice, actions):
        super().__init__()
        self.invoice = invoice
        self.actions = actions
        self.items = invoice.get("items", []).copy()
        self.setWindowTitle(f"تعديل الفاتورة رقم {invoice.get('invoice_id', '')}")
        self.setMinimumSize(800, 600)
        self.resize(1000, 700)
        
        layout = QVBoxLayout(self)
        
        # معلومات الفاتورة
        info_layout = QHBoxLayout()
        
        # اسم العميل
        customer_label = QLabel("اسم العميل:")
        self.customer_edit = QLineEdit(invoice.get("customer_name", ""))
        self.customer_edit.setPlaceholderText("أدخل اسم العميل")
        
        # إضافة اقتراحات للعملاء
        self.customer_completer = QCompleter()
        self.customer_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.customer_completer.setFilterMode(Qt.MatchContains)
        self.customer_edit.setCompleter(self.customer_completer)
        self.customer_edit.textChanged.connect(self._filter_customers)
        self._update_customer_suggestions()
        
        info_layout.addWidget(customer_label)
        info_layout.addWidget(self.customer_edit)
        layout.addLayout(info_layout)
        
        # جدول المنتجات
        products_label = QLabel("منتجات الفاتورة:")
        products_label.setStyleSheet("font-size: 14pt; font-weight: bold; margin: 10px 0;")
        layout.addWidget(products_label)
        
        self.items_table = QTableWidget(0, 5)
        self.items_table.setHorizontalHeaderLabels(["المعرف", "الاسم", "الكمية", "السعر", "إجراءات"])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.items_table.itemChanged.connect(self._on_item_changed)
        layout.addWidget(self.items_table)
        
        # أزرار إدارة المنتجات
        items_controls = QHBoxLayout()
        
        # إضافة منتج
        add_product_label = QLabel("اسم المنتج:")
        self.product_name_edit = QLineEdit()
        self.product_name_edit.setPlaceholderText("أدخل اسم المنتج")
        
        # إضافة اقتراحات للمنتجات
        self.product_completer = QCompleter()
        self.product_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.product_completer.setFilterMode(Qt.MatchContains)
        self.product_name_edit.setCompleter(self.product_completer)
        self.product_name_edit.textChanged.connect(self._filter_products)
        self._update_product_suggestions()
        
        qty_label = QLabel("الكمية:")
        self.product_qty_edit = QLineEdit()
        self.product_qty_edit.setPlaceholderText("1")
        
        add_btn = QPushButton("إضافة منتج")
        add_btn.clicked.connect(self._add_item)
        
        items_controls.addWidget(add_product_label)
        items_controls.addWidget(self.product_name_edit)
        items_controls.addWidget(qty_label)
        items_controls.addWidget(self.product_qty_edit)
        items_controls.addWidget(add_btn)
        items_controls.addStretch()
        
        layout.addLayout(items_controls)
        
        # الإجمالي
        self.total_label = QLabel("الإجمالي: 0.00 جنيه")
        self.total_label.setStyleSheet("font-size: 16pt; font-weight: bold; color: #2D9CDB; margin: 10px 0;")
        layout.addWidget(self.total_label)
        
        # أزرار الحفظ والإلغاء
        buttons = QHBoxLayout()
        
        save_btn = QPushButton("حفظ التعديلات")
        save_btn.setStyleSheet("background-color: #27AE60; color: white; font-size: 14pt; padding: 10px 20px;")
        save_btn.clicked.connect(self._save_changes)
        
        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setStyleSheet("background-color: #95A5A6; color: white; font-size: 14pt; padding: 10px 20px;")
        cancel_btn.clicked.connect(self.reject)
        
        buttons.addStretch()
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)
        
        # تحميل البيانات الحالية
        self._load_current_items()
        self._update_total()
    
    def _load_current_items(self):
        """تحميل المنتجات الحالية في الجدول"""
        self.items_table.setRowCount(len(self.items))
        for row, item in enumerate(self.items):
            self.items_table.setItem(row, 0, QTableWidgetItem(str(item.get("product_id", ""))))
            self.items_table.setItem(row, 1, QTableWidgetItem(item.get("name", "")))
            self.items_table.setItem(row, 2, QTableWidgetItem(str(item.get("qty", item.get("quantity", 1)))))
            self.items_table.setItem(row, 3, QTableWidgetItem(str(item.get("price", 0))))
            
            # زر حذف المنتج
            delete_btn = QPushButton("حذف")
            delete_btn.setStyleSheet("background-color: #E74C3C; color: white; font-size: 10px; padding: 4px 8px;")
            delete_btn.clicked.connect(lambda checked, r=row: self._remove_item(r))
            self.items_table.setCellWidget(row, 4, delete_btn)
    
    def _add_item(self):
        """إضافة منتج جديد للفاتورة"""
        try:
            name = self.product_name_edit.text().strip()
            if not name:
                QMessageBox.warning(self, "تنبيه", "أدخل اسم المنتج")
                return
            
            try:
                qty = int(self.product_qty_edit.text() or "1")
                if qty <= 0:
                    QMessageBox.warning(self, "تنبيه", "الكمية يجب أن تكون أكبر من صفر")
                    return
                # تحقق من الحد الأقصى للكمية
                if qty > 10000:
                    QMessageBox.warning(self, "تنبيه", "الكمية كبيرة جداً (أقل من 10,000)")
                    return
            except ValueError:
                QMessageBox.warning(self, "تنبيه", "أدخل كمية صحيحة")
                return
            
            # البحث عن المنتج
            results = self.actions.search_products(name)
            product = None
            for r in results:
                if r.get("name", "").strip() == name:
                    product = r
                    break
            if not product and results:
                product = results[0]
            
            if not product:
                QMessageBox.warning(self, "تنبيه", "المنتج غير موجود")
                return
            
            # التحقق من الكمية المتاحة في المخزن
            available_qty = product.get("quantity", 0)
            
            # حساب الكمية المطلوبة إجمالياً (الكمية الحالية + الكمية المضافة مسبقاً في الفاتورة)
            current_qty_in_invoice = 0
            for item in self.items:
                if item.get("product_id") == product["product_id"]:
                    current_qty_in_invoice += item.get("qty", item.get("quantity", 0))
            
            # الحصول على الكمية الأصلية في الفاتورة قبل التعديل
            original_qty_in_invoice = 0
            original_items = self.invoice.get("items", [])
            for item in original_items:
                if item.get("product_id") == product["product_id"]:
                    original_qty_in_invoice += item.get("qty", item.get("quantity", 0))
            
            # حساب الكمية الفعلية المتاحة (الكمية في المخزن + الكمية الأصلية في الفاتورة)
            effective_available_qty = available_qty + original_qty_in_invoice
            total_requested_qty = current_qty_in_invoice + qty
            
            if total_requested_qty > effective_available_qty:
                if effective_available_qty == 0:
                    QMessageBox.warning(
                        self, 
                        "تنبيه - نفد المخزون", 
                        f"عذراً، المنتج '{product['name']}' غير متوفر في المخزن.\n\n"
                        f"الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                        f"الكمية الأصلية في الفاتورة: {original_qty_in_invoice} قطعة"
                    )
                    # لا تتوفر أي كمية فعّالة
                    return
                else:
                    remaining_qty = effective_available_qty - current_qty_in_invoice
                    if remaining_qty <= 0:
                        QMessageBox.warning(
                            self, 
                            "تنبيه - تم إضافة كامل المخزون", 
                            f"تم إضافة كامل الكمية المتاحة من المنتج '{product['name']}' للفاتورة.\n\n"
                            f"الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                            f"الكمية الأصلية في الفاتورة: {original_qty_in_invoice} قطعة\n"
                            f"الكمية المضافة حالياً في التعديل: {current_qty_in_invoice} قطعة\n"
                            f"لا يمكن إضافة المزيد."
                        )
                        # لا يوجد المزيد لإضافته
                        return
                    else:
                        reply = QMessageBox.question(
                            self,
                            "تنبيه - كمية غير كافية",
                            f"الكمية المطلوبة ({qty} قطعة) أكبر من المتاح.\n\n"
                            f"تفاصيل المنتج '{product['name']}':\n"
                            f"• الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                            f"• الكمية الأصلية في الفاتورة: {original_qty_in_invoice} قطعة\n"
                            f"• الكمية المضافة حالياً في التعديل: {current_qty_in_invoice} قطعة\n"
                            f"• الكمية المتبقية المتاحة: {remaining_qty} قطعة\n\n"
                            f"هل تريد إضافة الكمية المتاحة فقط ({remaining_qty} قطعة)؟",
                            QMessageBox.Yes | QMessageBox.No,
                            QMessageBox.No
                        )
                        if reply == QMessageBox.Yes:
                            qty = remaining_qty
                        else:
                            # المستخدم رفض، لا نضيف
                            return
            
            # إضافة المنتج للقائمة
            self.items.append({
                "product_id": product["product_id"],
                "name": product["name"],
                "qty": qty,
                "price": product["price"]
            })
            
            # تحديث الجدول
            self._load_current_items()
            self._update_total()
            
            # مسح الحقول
            self.product_name_edit.clear()
            self.product_qty_edit.clear()
            
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في إضافة المنتج: {str(e)}")
    
    def _remove_item(self, row: int):
        """حذف منتج من الفاتورة"""
        try:
            if 0 <= row < len(self.items):
                item = self.items[row]
                reply = QMessageBox.question(
                    self,
                    "تأكيد الحذف",
                    f"هل تريد حذف المنتج '{item.get('name', '')}' من الفاتورة؟",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    del self.items[row]
                    self._load_current_items()
                    self._update_total()
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في حذف المنتج: {str(e)}")

    def _on_item_changed(self, item):
        """تحديث البيانات عند تغيير عنصر في الجدول"""
        try:
            if not item or item is None:
                return
            
            # تجنب التحديث المتكرر
            if hasattr(self, '_updating_invoice_item') and self._updating_invoice_item:
                return
                
            row = item.row()
            col = item.column()
            
            if 0 <= row < len(self.items):
                if col == 2:  # عمود الكمية
                    try:
                        new_qty = int(item.text())
                        if new_qty <= 0:
                            QMessageBox.warning(self, "تنبيه", "الكمية يجب أن تكون أكبر من صفر")
                            item.setText(str(self.items[row].get("qty", 1)))
                            return
                        
                        # التحقق من الكمية المتاحة
                        product_id = self.items[row].get("product_id")
                        product = self.actions.get_product_by_id(product_id)
                        
                        if product:
                            available_qty = product.get("quantity", 0)
                            
                            # الحصول على الكمية الأصلية لهذا المنتج في الفاتورة قبل التعديل
                            original_qty_for_product = 0
                            original_items = self.invoice.get("items", [])
                            for orig_item in original_items:
                                if orig_item.get("product_id") == product_id:
                                    original_qty_for_product += orig_item.get("qty", orig_item.get("quantity", 0))
                            
                            # حساب الكمية المطلوبة إجمالياً من هذا المنتج في الفاتورة المعدلة
                            total_qty_in_edited_invoice = 0
                            for i, inv_item in enumerate(self.items):
                                if inv_item.get("product_id") == product_id:
                                    if i == row:
                                        total_qty_in_edited_invoice += new_qty  # الكمية الجديدة
                                    else:
                                        total_qty_in_edited_invoice += inv_item.get("qty", inv_item.get("quantity", 0))
                            
                            # الكمية الفعلية المتاحة = الكمية في المخزن + الكمية الأصلية في الفاتورة
                            effective_available_qty = available_qty + original_qty_for_product
                            
                            if total_qty_in_edited_invoice > effective_available_qty:
                                max_allowed_qty = effective_available_qty - (total_qty_in_edited_invoice - new_qty)
                                
                                if max_allowed_qty <= 0:
                                    QMessageBox.warning(
                                        self,
                                        "تنبيه - كمية غير متاحة",
                                        f"لا يمكن تعديل كمية المنتج '{product['name']}'.\n\n"
                                        f"الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                                        f"الكمية الأصلية في الفاتورة: {original_qty_for_product} قطعة\n"
                                        f"الكمية المطلوبة إجمالياً: {total_qty_in_edited_invoice} قطعة\n"
                                        f"تم استنفاد كامل الكمية المتاحة."
                                    )
                                    item.setText(str(self.items[row].get("qty", 1)))
                                    return
                                else:
                                    reply = QMessageBox.question(
                                        self,
                                        "تنبيه - كمية غير كافية",
                                        f"الكمية المطلوبة ({new_qty} قطعة) أكبر من المتاح.\n\n"
                                        f"تفاصيل المنتج '{product['name']}':\n"
                                        f"• الكمية المتاحة في المخزن: {available_qty} قطعة\n"
                                        f"• الكمية الأصلية في الفاتورة: {original_qty_for_product} قطعة\n"
                                        f"• الحد الأقصى المسموح: {max_allowed_qty} قطعة\n\n"
                                        f"هل تريد تعديل الكمية إلى الحد الأقصى المسموح ({max_allowed_qty} قطعة)؟",
                                        QMessageBox.Yes | QMessageBox.No,
                                        QMessageBox.No
                                    )
                                    if reply == QMessageBox.Yes:
                                        new_qty = max_allowed_qty
                                        item.setText(str(new_qty))
                                    else:
                                        item.setText(str(self.items[row].get("qty", 1)))
                                        return
                        
                        self.items[row]["qty"] = new_qty
                        self._update_total()
                        
                    except ValueError:
                        QMessageBox.warning(self, "تنبيه", "أدخل كمية صحيحة")
                        item.setText(str(self.items[row].get("qty", 1)))
                elif col == 3:  # عمود السعر
                    try:
                        new_price = float(item.text())
                        if new_price >= 0:
                            self.items[row]["price"] = new_price
                            self._update_total()
                        else:
                            QMessageBox.warning(self, "تنبيه", "السعر يجب أن يكون أكبر من أو يساوي صفر")
                            item.setText(str(self.items[row].get("price", 0)))
                    except ValueError:
                        QMessageBox.warning(self, "تنبيه", "أدخل سعر صحيح")
                        item.setText(str(self.items[row].get("price", 0)))
        except Exception as e:
            print(f"خطأ في تحديث العنصر: {e}")

    def _update_total(self):
        """تحديث الإجمالي"""
        total = sum(item.get("price", 0) * item.get("qty", item.get("quantity", 0)) for item in self.items)
        self.total_label.setText(f"الإجمالي: {total:.2f} جنيه")
    
    def _update_customer_suggestions(self):
        """تحديث اقتراحات العملاء"""
        try:
            customers = self.actions.get_customers()
            customer_names = [c.get("name", "") for c in customers]
            from PySide6.QtCore import QStringListModel
            model = QStringListModel(customer_names)
            self.customer_completer.setModel(model)
        except Exception as e:
            print(f"خطأ في تحديث اقتراحات العملاء: {e}")
    
    def _filter_customers(self, text: str):
        """تصفية العملاء"""
        try:
            matches = self.actions.search_customers(text)
            customer_names = [c.get("name", "") for c in matches]
            from PySide6.QtCore import QStringListModel
            model = QStringListModel(customer_names)
            self.customer_completer.setModel(model)
        except Exception as e:
            print(f"خطأ في تصفية العملاء: {e}")
    
    def _update_product_suggestions(self):
        """تحديث اقتراحات المنتجات"""
        try:
            products = self.actions.get_products()
            product_names = [p.get("name", "") for p in products]
            from PySide6.QtCore import QStringListModel
            model = QStringListModel(product_names)
            self.product_completer.setModel(model)
        except Exception as e:
            print(f"خطأ في تحديث اقتراحات المنتجات: {e}")
    
    def _filter_products(self, text: str):
        """تصفية المنتجات"""
        try:
            results = self.actions.search_products(text)
            product_names = [r.get("name", "") for r in results]
            from PySide6.QtCore import QStringListModel
            model = QStringListModel(product_names)
            self.product_completer.setModel(model)
        except Exception as e:
            print(f"خطأ في تصفية المنتجات: {e}")
    
    def _save_changes(self):
        """حفظ التعديلات"""
        try:
            customer_name = self.customer_edit.text().strip()
            if not customer_name:
                QMessageBox.warning(self, "تنبيه", "أدخل اسم العميل")
                return
            
            if not self.items:
                QMessageBox.warning(self, "تنبيه", "أضف منتجات للفاتورة")
                return
            
            # حساب الإجمالي
            total = sum(item.get("price", 0) * item.get("qty", item.get("quantity", 0)) for item in self.items)
            
            # تحديث الفاتورة
            success = self.actions.update_invoice(
                self.invoice.get("invoice_id"),
                customer_name,
                self.items,
                total
            )
            
            if success:
                QMessageBox.information(self, "تم", "تم تحديث الفاتورة بنجاح")
                self.accept()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في تحديث الفاتورة")
                
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في حفظ التعديلات: {str(e)}")


class PaymentDialog(QDialog):
    """نافذة دفع الفاتورة"""
    def __init__(self, invoice, actions):
        super().__init__()
        self.invoice = invoice
        self.actions = actions
        self.setWindowTitle(f"دفع الفاتورة رقم {invoice.get('invoice_id', '')}")
        self.setMinimumSize(500, 400)
        self.resize(600, 450)
        
        layout = QVBoxLayout(self)
        
        # معلومات الفاتورة
        info_layout = QVBoxLayout()
        
        total = invoice.get("total", 0)
        paid_amount = invoice.get("paid_amount", 0)
        remaining_amount = invoice.get("remaining_amount", total)
        
        # إجمالي الفاتورة
        total_label = QLabel(f"إجمالي الفاتورة: {total:.2f} جنيه")
        total_label.setStyleSheet("font-weight: bold; font-size: 14pt; color: #2C3E50;")
        info_layout.addWidget(total_label)
        
        # المبلغ المدفوع
        paid_label = QLabel(f"المبلغ المدفوع: {paid_amount:.2f} جنيه")
        paid_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #27AE60;")
        info_layout.addWidget(paid_label)
        
        # المبلغ المتبقي
        remaining_label = QLabel(f"المبلغ المتبقي: {remaining_amount:.2f} جنيه")
        if remaining_amount > 0:
            remaining_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #E74C3C;")
        else:
            remaining_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #27AE60;")
        info_layout.addWidget(remaining_label)
        layout.addLayout(info_layout)
        
        # مبلغ الدفع
        amount_layout = QHBoxLayout()
        amount_layout.addWidget(QLabel("مبلغ الدفع:"))
        self.amount_edit = QLineEdit()
        self.amount_edit.setPlaceholderText("أدخل المبلغ")
        self.amount_edit.textChanged.connect(self._on_amount_changed)
        amount_layout.addWidget(self.amount_edit)
        layout.addLayout(amount_layout)
        
        # أزرار
        buttons_layout = QHBoxLayout()
        
        pay_btn = QPushButton("دفع")
        pay_btn.setStyleSheet("background-color: #27AE60; color: white; font-size: 14pt; padding: 10px 20px;")
        pay_btn.clicked.connect(self._process_payment)
        
        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setStyleSheet("background-color: #95A5A6; color: white; font-size: 14pt; padding: 10px 20px;")
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(pay_btn)
        buttons_layout.addWidget(cancel_btn)
        layout.addLayout(buttons_layout)
    
    def _on_amount_changed(self, text):
        """تغيير مبلغ الدفع"""
        try:
            amount = float(text) if text else 0
            remaining = self.invoice.get("remaining_amount", self.invoice.get("total", 0))
            if amount > remaining:
                self.amount_edit.setText(str(remaining))
        except ValueError:
            pass
    
    def _process_payment(self):
        """معالجة الدفع"""
        try:
            amount = float(self.amount_edit.text() or "0")
            
            if amount <= 0:
                QMessageBox.warning(self, "تنبيه", "مبلغ الدفع يجب أن يكون أكبر من صفر")
                return
                
            # تحقق من الحد الأقصى لمبلغ الدفع (حماية من الأخطاء)
            if amount > 1000000:  # مليون جنيه
                QMessageBox.warning(self, "تنبيه", "مبلغ الدفع كبير جداً. يرجى التحقق من المبلغ")
                return
            
            remaining = self.invoice.get("remaining_amount", self.invoice.get("total", 0))
            if amount > remaining:
                QMessageBox.warning(self, "تنبيه", f"المبلغ أكبر من المتبقي ({remaining:.2f} جنيه)")
                return
            
            # إضافة الدفعة
            success = self.actions.add_payment_to_invoice(
                self.invoice.get("invoice_id"), 
                amount
            )
            
            if success:
                QMessageBox.information(self, "تم", f"تم إضافة دفعة {amount:.2f} جنيه بنجاح")
                self.accept()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في إضافة الدفعة")
                
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "أدخل مبلغ صحيح")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في معالجة الدفع: {str(e)}")


class NewCustomerDialog(QDialog):
    """نافذة إدخال بيانات العميل الجديد"""
    def __init__(self, customer_name, actions):
        super().__init__()
        self.actions = actions
        self.setWindowTitle("إضافة عميل جديد")
        self.setMinimumSize(400, 300)
        self.resize(500, 350)
        
        layout = QVBoxLayout(self)
        
        # عنوان
        title_label = QLabel("إضافة عميل جديد")
        title_label.setStyleSheet("font-size: 18pt; font-weight: bold; color: #2D9CDB; margin: 10px 0;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # اسم العميل
        name_layout = QHBoxLayout()
        name_label = QLabel("اسم العميل:")
        self.name_edit = QLineEdit(customer_name)
        self.name_edit.setPlaceholderText("أدخل اسم العميل")
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)
        
        # رقم الهاتف
        phone_layout = QHBoxLayout()
        phone_label = QLabel("رقم الهاتف:")
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("أدخل رقم الهاتف")
        phone_layout.addWidget(phone_label)
        phone_layout.addWidget(self.phone_edit)
        layout.addLayout(phone_layout)
        
        # العنوان
        address_layout = QHBoxLayout()
        address_label = QLabel("العنوان:")
        self.address_edit = QLineEdit()
        self.address_edit.setPlaceholderText("أدخل العنوان")
        address_layout.addWidget(address_label)
        address_layout.addWidget(self.address_edit)
        layout.addLayout(address_layout)
        
        # الديون الحالية
        debt_layout = QHBoxLayout()
        debt_label = QLabel("الديون الحالية:")
        self.debt_edit = QLineEdit("0")
        self.debt_edit.setPlaceholderText("0")
        debt_layout.addWidget(debt_label)
        debt_layout.addWidget(self.debt_edit)
        layout.addLayout(debt_layout)
        
        # أزرار
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton("حفظ")
        save_btn.setStyleSheet("background-color: #27AE60; color: white; font-size: 14pt; padding: 10px 20px;")
        save_btn.clicked.connect(self._save_customer)
        
        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setStyleSheet("background-color: #95A5A6; color: white; font-size: 14pt; padding: 10px 20px;")
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        layout.addLayout(buttons_layout)
    
    def _save_customer(self):
        """حفظ بيانات العميل الجديد"""
        try:
            name = self.name_edit.text().strip()
            phone = self.phone_edit.text().strip()
            address = self.address_edit.text().strip()
            
            print(f"محاولة إضافة عميل جديد: {name}, {phone}, {address}")
            
            if not name:
                QMessageBox.warning(self, "تنبيه", "أدخل اسم العميل")
                return
            
            try:
                debt = float(self.debt_edit.text() or "0")
                if debt < 0:
                    QMessageBox.warning(self, "تنبيه", "الديون لا يمكن أن تكون بالسالب")
                    return
            except ValueError:
                QMessageBox.warning(self, "تنبيه", "أدخل مبلغ ديون صحيح")
                return
            
            print(f"الديون المدخلة: {debt}")
            
            # إضافة العميل
            success = self.actions.add_customer(name, phone, address, debt)
            print(f"نتيجة إضافة العميل: {success}")
            
            if success:
                QMessageBox.information(self, "تم", "تم إضافة العميل بنجاح")
                self.accept()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في إضافة العميل")
                
        except Exception as e:
            print(f"خطأ في حفظ بيانات العميل: {e}")
            QMessageBox.warning(self, "خطأ", f"فشل في حفظ بيانات العميل: {str(e)}")


class SettingsPage(QWidget):
    def __init__(self, actions):
        super().__init__()
        self.actions = actions
        layout = QVBoxLayout(self)
        header = QLabel("الإعدادات")
        header.setProperty("class", "title")
        pass_label = QLabel("تغيير كلمة المرور")
        
        # إنشاء حاوية لكلمة المرور مع أيقونة الإظهار
        password_container = QWidget()
        password_layout = QHBoxLayout(password_container)
        password_layout.setContentsMargins(0, 0, 0, 0)
        
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        self.pass_edit.returnPressed.connect(self._save)
        self.pass_edit.setPlaceholderText("أدخل كلمة المرور الجديدة...")
        self.pass_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 1px solid #ddd;
                border-radius: 6px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #28a745;
                outline: none;
            }
        """)
        
        # زر إظهار/إخفاء كلمة المرور
        self.show_password_btn = QPushButton("👁️")
        self.show_password_btn.setFixedSize(32, 32)
        self.show_password_btn.setToolTip("اضغط لإظهار كلمة المرور")
        self.show_password_btn.setStyleSheet("""
            QPushButton {
                border: 1px solid #ddd;
                border-radius: 16px;
                background-color: #f8f9fa;
                font-size: 14px;
                color: #6c757d;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #e9ecef;
                border-color: #adb5bd;
                color: #495057;
            }
            QPushButton:pressed {
                background-color: #dee2e6;
                border-color: #6c757d;
            }
        """)
        self.show_password_btn.clicked.connect(self._toggle_password_visibility)
        self.password_visible = False
        
        password_layout.addWidget(self.pass_edit)
        password_layout.addSpacing(5)
        password_layout.addWidget(self.show_password_btn)
        
        save_btn = QPushButton("حفظ")
        save_btn.clicked.connect(self._save)
        
        layout.addWidget(header)
        layout.addWidget(pass_label)
        layout.addWidget(password_container)
        layout.addWidget(save_btn)

    def _toggle_password_visibility(self):
        """تبديل إظهار/إخفاء كلمة المرور"""
        if self.password_visible:
            self.pass_edit.setEchoMode(QLineEdit.Password)
            self.show_password_btn.setText("●●●")
            self.show_password_btn.setToolTip("اضغط لإظهار كلمة المرور")
            self.password_visible = False
        else:
            self.pass_edit.setEchoMode(QLineEdit.Normal)
            self.show_password_btn.setText("ABC")
            self.show_password_btn.setToolTip("اضغط لإخفاء كلمة المرور")
            self.password_visible = True
    
    def _save(self):
        if not self.pass_edit.text():
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال كلمة مرور جديدة")
            return
        
        # تأكيد من المستخدم
        reply = QMessageBox.question(
            self, 
            "تأكيد", 
            "هل أنت متأكد من تغيير كلمة المرور؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success = self.actions.update_admin_password(self.pass_edit.text())
            if success:
                QMessageBox.information(self, "تم", "تم تغيير كلمة المرور بنجاح")
                self.pass_edit.clear()  # مسح الحقل بعد الحفظ
            else:
                QMessageBox.warning(self, "خطأ", "فشل في تغيير كلمة المرور")


class MainWindow(QWidget):
    def __init__(self, actions):
        super().__init__()
        self.actions = actions
        self.actions.main_window = self  # تعيين المرجع للصفحة الرئيسية
        self.setWindowTitle("🔑 نظام إدارة محل قطع الغيار")
        # إنشاء أيقونة بسيطة باستخدام رمز المفتاح
        from PySide6.QtGui import QPixmap, QPainter, QFont, QColor
        from PySide6.QtCore import Qt
        
        # إنشاء أيقونة بسيطة
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # رسم خلفية دائرية زرقاء
        painter.setBrush(QColor(0, 123, 255))
        painter.setPen(QColor(0, 86, 179))
        painter.drawEllipse(2, 2, 28, 28)
        
        # إضافة رمز المفتاح
        font = QFont("Arial", 16)
        painter.setFont(font)
        painter.setPen(Qt.white)
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "🔑")
        
        painter.end()
        self.setWindowIcon(QIcon(pixmap))
        self.resize(1600, 1000)
        self.setMinimumSize(1400, 900)

        root = QHBoxLayout(self)

        # Sidebar
        sidebar = QWidget(); sidebar.setProperty("class", "sidebar")
        sbl = QVBoxLayout(sidebar)
        
        # عنوان البرنامج مع أيقونة المفتاح
        app_title = QLabel("🔑 نظام إدارة قطع الغيار")
        app_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                padding: 15px;
                text-align: center;
                background-color: #ecf0f1;
                border-radius: 8px;
                margin-bottom: 10px;
            }
        """)
        app_title.setAlignment(Qt.AlignCenter)
        sbl.addWidget(app_title)
        
        btn_dashboard = QPushButton("🏠 لوحة التحكم"); btn_dashboard.clicked.connect(lambda: self.stack.slide_to(0))
        btn_products = QPushButton("📦 المنتجات"); btn_products.clicked.connect(lambda: (self.products.refresh(), self.stack.slide_to(1)))
        btn_customers = QPushButton("👥 العملاء"); btn_customers.clicked.connect(lambda: (self.customers.refresh(), self.stack.slide_to(2)))
        btn_invoices = QPushButton("📊 الفواتير"); btn_invoices.clicked.connect(lambda: (self.invoices.refresh(), self.stack.slide_to(3)))
        btn_settings = QPushButton("⚙️ الإعدادات"); btn_settings.clicked.connect(lambda: self.stack.slide_to(4))
        for b in (btn_dashboard, btn_products, btn_customers, btn_invoices, btn_settings):
            sbl.addWidget(b)
        sbl.addStretch(1)

        # Pages
        self.stack = AnimatedStack()
        self.dashboard = DashboardPage(actions)
        self.products = ProductsPage(actions)
        self.customers = CustomersPage(actions)
        self.invoices = InvoicesPage(actions)
        self.settings = SettingsPage(actions)
        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(self.products)
        self.stack.addWidget(self.customers)
        self.stack.addWidget(self.invoices)
        self.stack.addWidget(self.settings)

        root.addWidget(sidebar)
        root.addWidget(self.stack, 1)


class LoginWindow(QWidget):
    def __init__(self, actions, on_success):
        super().__init__()
        self.actions = actions
        self.on_success = on_success
        self.setWindowTitle("تسجيل الدخول")
        layout = QVBoxLayout(self)
        self.page = LoginPage(self._on_login)
        layout.addWidget(self.page)

    def _on_login(self, password: str):
        if self.actions.verify_admin_password(password):
            self.on_success()
            self.close()
        else:
            QMessageBox.warning(self, "خطأ", "كلمة المرور غير صحيحة")


class ProductDetailsDialog(QDialog):
    def __init__(self, product: Dict[str, Any]):
        super().__init__()
        self.setWindowTitle("تفاصيل المنتج")
        self.setMinimumSize(500, 600)
        self.resize(700, 700)
        
        lay = QVBoxLayout(self)
        
        # صورة المنتج
        img_label = QLabel()
        img_label.setAlignment(Qt.AlignCenter)
        img_path = product.get('image_path','')
        if img_path:
            pm = QPixmap(img_path)
            if not pm.isNull():
                img_label.setPixmap(pm.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                img_label.setText("خطأ في تحميل الصورة")
                img_label.setStyleSheet("color: #999; font-size: 14pt;")
        else:
            img_label.setText("لا توجد صورة متاحة")
            img_label.setStyleSheet("color: #999; font-size: 14pt; font-style: italic;")
        
        # معلومات المنتج
        info_layout = QVBoxLayout()
        name = QLabel(f"الاسم: {product.get('name','')}")
        name.setStyleSheet("font-size: 16pt; font-weight: bold; color: #2D3748; margin: 10px;")
        
        price = QLabel(f"السعر: {product.get('price','')} جنيه")
        price.setStyleSheet("font-size: 14pt; color: #4A5568; margin: 5px;")
        
        qty = QLabel(f"الكمية: {product.get('quantity','')} قطعة")
        qty.setStyleSheet("font-size: 14pt; color: #4A5568; margin: 5px;")
        
        # حساب صافي السعر
        total_price = float(product.get('price', 0)) * int(product.get('quantity', 0))
        total = QLabel(f"صافي السعر: {total_price:.2f} جنيه")
        total.setStyleSheet("font-size: 16pt; font-weight: bold; color: #E53E3E; margin: 10px;")
        
        info_layout.addWidget(name)
        info_layout.addWidget(price)
        info_layout.addWidget(qty)
        info_layout.addWidget(total)
        
        lay.addWidget(img_label)
        lay.addLayout(info_layout)
        
        # أزرار
        btns = QHBoxLayout()
        close_btn = QPushButton("إغلاق")
        close_btn.setStyleSheet("font-size: 12pt; padding: 8px 20px;")
        close_btn.clicked.connect(self.accept)
        btns.addStretch(1)
        btns.addWidget(close_btn)
        lay.addLayout(btns)


class CustomerInvoicesDialog(QDialog):
    def __init__(self, customer_name: str, invoices: List[Dict[str, Any]], actions):
        super().__init__()
        self.customer_name = customer_name
        self.invoices = invoices
        self.actions = actions
        self.setWindowTitle(f"فواتير العميل: {customer_name}")
        self.setMinimumSize(900, 700)
        self.resize(1100, 800)
        
        lay = QVBoxLayout(self)
        
        # معلومات العميل والرصيد
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel(f"العميل: {customer_name}"))
        unpaid_debt = sum(float(inv.get("remaining_amount", inv.get("total", 0))) for inv in invoices)
        info_layout.addWidget(QLabel(f"الديون غير المدفوعة: {unpaid_debt} جنيه"))
        lay.addLayout(info_layout)
        
        # أزرار الفلترة
        filter_layout = QHBoxLayout()
        all_btn = QPushButton("جميع الفواتير")
        all_btn.clicked.connect(lambda: self._filter_invoices(None))
        paid_btn = QPushButton("الفواتير المدفوعة")
        paid_btn.clicked.connect(lambda: self._filter_invoices(True))
        unpaid_btn = QPushButton("الفواتير غير المدفوعة")
        unpaid_btn.clicked.connect(lambda: self._filter_invoices(False))
        unpaid_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        
        filter_layout.addWidget(all_btn)
        filter_layout.addWidget(paid_btn)
        filter_layout.addWidget(unpaid_btn)
        filter_layout.addStretch()  # إضافة مسافة فارغة
        lay.addLayout(filter_layout)
        
        # جدول الفواتير
        self.invoices_table = QTableWidget(0, 9)
        self.invoices_table.setHorizontalHeaderLabels(["الرقم", "التاريخ", "الوقت", "تفاصيل الدفع", "الحالة", "عرض", "دفع", "تعديل", "حذف"])
        self.invoices_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.invoices_table.verticalHeader().setDefaultSectionSize(50)
        
        # عرض جميع الفواتير بشكل افتراضي
        self._populate_table(invoices)
        lay.addWidget(self.invoices_table)
        
        # أزرار
        btns = QHBoxLayout()
        close_btn = QPushButton("إغلاق")
        close_btn.clicked.connect(self.accept)
        btns.addStretch(1)
        btns.addWidget(close_btn)
        lay.addLayout(btns)
    
    def _populate_table(self, invoices):
        """Populate the invoices table with the given invoices."""
        self.invoices_table.setRowCount(0)
        for inv in invoices:
            row = self.invoices_table.rowCount()
            self.invoices_table.insertRow(row)
            self.invoices_table.setItem(row, 0, QTableWidgetItem(str(inv.get("invoice_id", ""))))
            
            # فصل التاريخ والوقت في أعمدة منفصلة
            date_str = inv.get("date_formatted", inv.get("date", ""))
            if 'T' in date_str:
                date_part, time_part = date_str.split('T')
                time_part = time_part.split('.')[0]
                if ':' in time_part:
                    time_parts = time_part.split(':')
                    time_part = f"{time_parts[0]}:{time_parts[1]}"  # إزالة الثواني
            else:
                # إذا لم يكن هناك T، افصل التاريخ والوقت من المسافة
                if ' ' in date_str:
                    date_part, time_part = date_str.split(' ', 1)
                    if ':' in time_part:
                        time_parts = time_part.split(':')
                        time_part = f"{time_parts[0]}:{time_parts[1]}"  # إزالة الثواني
                else:
                    date_part = date_str
                    time_part = "00:00"
            
            self.invoices_table.setItem(row, 1, QTableWidgetItem(date_part))  # التاريخ
            self.invoices_table.setItem(row, 2, QTableWidgetItem(time_part))  # الوقت
            
            # عرض تفاصيل الدفع في عمود الإجمالي
            total = inv.get('total', 0)
            paid_amount = inv.get('paid_amount', 0)
            remaining_amount = inv.get('remaining_amount', total)
            
            if paid_amount > 0:
                payment_info = f"إجمالي: {total:.2f}\nمدفوع: {paid_amount:.2f}\nمتبقي: {remaining_amount:.2f}"
            else:
                payment_info = f"إجمالي: {total:.2f}\nغير مدفوع"
            
            self.invoices_table.setItem(row, 3, QTableWidgetItem(payment_info))  # تفاصيل الدفع
            
            # حالة الدفع كزر ملون وقابل للنقر
            paid_status = "مدفوعة" if inv.get("paid", False) else "غير مدفوعة"
            
            # إنشاء حاوية للزر مع تنسيق مركزي
            status_widget = QWidget()
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(2, 2, 2, 2)
            status_layout.setAlignment(Qt.AlignCenter)
            
            status_btn = QPushButton(paid_status)
            status_btn.setFixedSize(80, 35)
            
            if inv.get("paid", False):
                # أخضر للفواتير المدفوعة
                status_btn.setStyleSheet("background-color: #228B22; color: white; border-radius: 4px; font-weight: bold; font-size: 10px; border: none;")
            else:
                # أحمر للفواتير غير المدفوعة
                status_btn.setStyleSheet("background-color: #DC143C; color: white; border-radius: 4px; font-weight: bold; font-size: 10px; border: none;")
            
            # جعل الزر قابل للنقر لتغيير حالة الدفع
            status_btn.clicked.connect(lambda _=False, x=inv: self._toggle_payment_status(x))
            status_layout.addWidget(status_btn)
            self.invoices_table.setCellWidget(row, 4, status_widget)
            
            # زر عرض الفاتورة
            view_widget = QWidget()
            view_layout = QHBoxLayout(view_widget)
            view_layout.setContentsMargins(2, 2, 2, 2)
            view_layout.setAlignment(Qt.AlignCenter)
            
            view_btn = QPushButton("عرض")
            view_btn.setStyleSheet("background-color: #27AE60; color: white; border-radius: 4px; font-weight: bold; font-size: 10px; border: none;")
            view_btn.setFixedSize(60, 35)
            view_btn.clicked.connect(lambda _=False, x=inv: self._view_invoice(x))
            view_layout.addWidget(view_btn)
            self.invoices_table.setCellWidget(row, 5, view_widget)
            
            # زر دفع الفاتورة
            payment_widget = QWidget()
            payment_layout = QHBoxLayout(payment_widget)
            payment_layout.setContentsMargins(2, 2, 2, 2)
            payment_layout.setAlignment(Qt.AlignCenter)
            
            payment_btn = QPushButton("دفع")
            payment_btn.setStyleSheet("background-color: #9B59B6; color: white; border-radius: 4px; font-weight: bold; font-size: 10px; border: none;")
            payment_btn.setFixedSize(60, 35)
            payment_btn.clicked.connect(lambda _=False, x=inv: self._payment_invoice(x))
            payment_layout.addWidget(payment_btn)
            self.invoices_table.setCellWidget(row, 6, payment_widget)
            
            # زر تعديل الفاتورة
            edit_widget = QWidget()
            edit_layout = QHBoxLayout(edit_widget)
            edit_layout.setContentsMargins(2, 2, 2, 2)
            edit_layout.setAlignment(Qt.AlignCenter)
            
            edit_btn = QPushButton("تعديل")
            edit_btn.setStyleSheet("background-color: #F39C12; color: white; border-radius: 4px; font-weight: bold; font-size: 10px; border: none;")
            edit_btn.setFixedSize(60, 35)
            edit_btn.clicked.connect(lambda _=False, x=inv: self._edit_invoice(x))
            edit_layout.addWidget(edit_btn)
            self.invoices_table.setCellWidget(row, 7, edit_widget)
            
            # زر حذف الفاتورة
            delete_widget = QWidget()
            delete_layout = QHBoxLayout(delete_widget)
            delete_layout.setContentsMargins(2, 2, 2, 2)
            delete_layout.setAlignment(Qt.AlignCenter)
            
            delete_btn = QPushButton("حذف")
            delete_btn.setStyleSheet("background-color: #E74C3C; color: white; border-radius: 4px; font-weight: bold; font-size: 10px; border: none;")
            delete_btn.setFixedSize(60, 35)
            delete_btn.clicked.connect(lambda _=False, x=inv: self._delete_invoice(x))
            delete_layout.addWidget(delete_btn)
            self.invoices_table.setCellWidget(row, 8, delete_widget)
    
    def _filter_invoices(self, paid_status):
        """Filter invoices by payment status."""
        if paid_status is None:
            # عرض جميع الفواتير
            filtered_invoices = self.actions.get_customer_invoices(self.customer_name)
        else:
            filtered_invoices = self.actions.get_customer_invoices_by_status(self.customer_name, paid_status)
        self._populate_table(filtered_invoices)
    
    def _view_invoice(self, invoice):
        dlg = InvoiceDetailsDialog(invoice, self.actions)
        dlg.exec()
    
    def _payment_invoice(self, invoice):
        """دفع فاتورة"""
        try:
            dialog = PaymentDialog(invoice, self.actions)
            if dialog.exec() == QDialog.Accepted:
                self._populate_table(self.actions.get_customer_invoices(self.customer_name))
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في دفع الفاتورة: {str(e)}")
    
    def _edit_invoice(self, invoice):
        """تعديل الفاتورة"""
        try:
            dialog = EditInvoiceDialog(invoice, self.actions)
            if dialog.exec() == QDialog.Accepted:
                self._populate_table(self.actions.get_customer_invoices(self.customer_name))
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في تعديل الفاتورة: {str(e)}")
    
    def _delete_invoice(self, invoice):
        """حذف فاتورة"""
        try:
            reply = QMessageBox.question(self, "تأكيد الحذف", 
                                       f"هل أنت متأكد من حذف الفاتورة رقم {invoice.get('invoice_id', '')}؟",
                                       QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                success = self.actions.delete_invoice(invoice.get("invoice_id"))
                if success:
                    QMessageBox.information(self, "تم", "تم حذف الفاتورة بنجاح")
                    self.refresh()
                else:
                    QMessageBox.warning(self, "خطأ", "فشل في حذف الفاتورة")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في حذف الفاتورة: {str(e)}")

    def _toggle_payment_status(self, invoice):
        """تغيير حالة دفع الفاتورة"""
        try:
            invoice_id = invoice.get("invoice_id")
            current_status = invoice.get("paid", False)
            new_status = not current_status
            
            # تحديث حالة الدفع في قاعدة البيانات
            success = self.actions.update_invoice_payment_status(invoice_id, new_status)
            
            if success:
                status_text = "مدفوعة" if new_status else "غير مدفوعة"
                QMessageBox.information(self, "تم", f"تم تحديث حالة الفاتورة إلى: {status_text}")
                self.refresh()  # تحديث الجدول
            else:
                QMessageBox.warning(self, "خطأ", "فشل في تحديث حالة الدفع")
                
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في تحديث حالة الدفع: {str(e)}")

    def _export_pdf_via_excel(self, invoice):
        try:
            path = self.actions.export_pdf_via_excel(invoice)
            QMessageBox.information(self, "تم", f"تم طباعة الفاتورة بالعربية:\n{path}")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في طباعة الفاتورة: {str(e)}")
    
    def _delete_old_paid(self):
        """Delete old paid invoices after confirmation."""
        reply = QMessageBox.question(
            self, 
            "تأكيد الحذف", 
            "هل تريد حذف جميع الفواتير المدفوعة التي مضى عليها أكثر من شهر؟\nهذا الإجراء لا يمكن التراجع عنه.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                deleted_count = self.actions.delete_old_paid_invoices()
                if deleted_count > 0:
                    QMessageBox.information(self, "تم", f"تم حذف {deleted_count} فاتورة مدفوعة قديمة بنجاح")
                else:
                    QMessageBox.information(self, "معلومات", "لا توجد فواتير مدفوعة قديمة لحذفها")
                # تحديث الجدول لعرض الفواتير غير المدفوعة فقط
                self._filter_invoices(False)
            except Exception as e:
                QMessageBox.warning(self, "خطأ", f"فشل في حذف الفواتير: {str(e)}")


class InvoiceDetailsDialog(QDialog):
    def __init__(self, invoice: Dict[str, Any], actions=None):
        super().__init__()
        self.invoice = invoice
        self.actions = actions
        self.setWindowTitle(f"تفاصيل الفاتورة رقم {invoice.get('invoice_id', '')}")
        self.setMinimumSize(700, 500)
        self.resize(900, 600)
        lay = QVBoxLayout(self)
        
        # معلومات الفاتورة
        info_layout = QVBoxLayout()
        
        # رقم الفاتورة
        invoice_id_label = QLabel(f"رقم الفاتورة: {invoice.get('invoice_id', '')}")
        invoice_id_label.setStyleSheet("font-size: 16pt; font-weight: bold; color: #2D9CDB;")
        info_layout.addWidget(invoice_id_label)
        
        # تحليل التاريخ والوقت بشكل منظم
        date_str = invoice.get('date_formatted', invoice.get('date', ''))
        if 'T' in date_str:
            date_part, time_part = date_str.split('T')
            time_part = time_part.split('.')[0]  # إزالة الميكروثانية
            # إزالة الثواني من الوقت
            if ':' in time_part:
                time_parts = time_part.split(':')
                time_part = f"{time_parts[0]}:{time_parts[1]}"
        elif ' ' in date_str:
            # تنسيق "2025-09-20 11:06"
            date_part, time_part = date_str.split(' ', 1)
            if ':' in time_part:
                time_parts = time_part.split(':')
                time_part = f"{time_parts[0]}:{time_parts[1]}"
        else:
            date_part = date_str
            time_part = "00:00"
        
        # التاريخ في سطر منفصل
        date_label = QLabel(f"📅 التاريخ: {date_part}")
        date_label.setStyleSheet("font-size: 12pt; padding: 5px;")
        info_layout.addWidget(date_label)
        
        # الوقت في سطر منفصل
        time_label = QLabel(f"🕐 الوقت: {time_part}")
        time_label.setStyleSheet("font-size: 12pt; padding: 5px;")
        info_layout.addWidget(time_label)
        
        # العميل
        customer_label = QLabel(f"👤 العميل: {invoice.get('customer_name', '')}")
        customer_label.setStyleSheet("font-size: 12pt; padding: 5px;")
        info_layout.addWidget(customer_label)
        
        lay.addLayout(info_layout)
        
        # حالة الدفع
        paid_status = "مدفوعة" if invoice.get("paid", False) else "غير مدفوعة"
        status_label = QLabel(f"الحالة: {paid_status}")
        if invoice.get("paid", False):
            status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            status_label.setStyleSheet("color: red; font-weight: bold;")
        lay.addWidget(status_label)
        
        # جدول الأصناف
        items_table = QTableWidget(0, 4)
        items_table.setHorizontalHeaderLabels(["المعرف", "الاسم", "الكمية", "السعر"])
        items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        for item in invoice.get("items", []):
            row = items_table.rowCount()
            items_table.insertRow(row)
            items_table.setItem(row, 0, QTableWidgetItem(str(item.get("product_id", ""))))
            items_table.setItem(row, 1, QTableWidgetItem(item.get("name", "")))
            items_table.setItem(row, 2, QTableWidgetItem(str(item.get("qty", ""))))
            items_table.setItem(row, 3, QTableWidgetItem(str(item.get("price", ""))))
        
        lay.addWidget(items_table)
        
        # تفاصيل المبالغ
        total = invoice.get('total', 0)
        paid_amount = invoice.get('paid_amount', 0)
        remaining_amount = invoice.get('remaining_amount', total)
        
        # الإجمالي
        total_label = QLabel(f"الإجمالي: {total:.2f} جنيه")
        total_label.setStyleSheet("font-weight: bold; font-size: 14pt;")
        lay.addWidget(total_label)
        
        # المبلغ المدفوع
        paid_label = QLabel(f"المبلغ المدفوع: {paid_amount:.2f} جنيه")
        paid_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #27AE60;")
        lay.addWidget(paid_label)
        
        # المبلغ المتبقي
        remaining_label = QLabel(f"المبلغ المتبقي: {remaining_amount:.2f} جنيه")
        if remaining_amount > 0:
            remaining_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #E74C3C;")
        else:
            remaining_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #27AE60;")
        lay.addWidget(remaining_label)
        
        # أزرار
        btns = QHBoxLayout()
        
        # زر تصدير PDF
        pdf_btn = QPushButton("تصدير PDF")
        pdf_btn.setStyleSheet("background-color: #2D9CDB; color: white; font-weight: bold; padding: 8px 16px;")
        pdf_btn.clicked.connect(self._export_pdf)
        btns.addWidget(pdf_btn)
        
        if not invoice.get("paid", False) and self.actions:
            mark_paid_btn = QPushButton("تم الدفع")
            mark_paid_btn.setStyleSheet("background-color: #27AE60; color: white;")
            mark_paid_btn.clicked.connect(self._mark_paid)
            btns.addWidget(mark_paid_btn)
        
        close_btn = QPushButton("إغلاق")
        close_btn.clicked.connect(self.accept)
        btns.addStretch(1)
        btns.addWidget(close_btn)
        lay.addLayout(btns)
    
    def _export_pdf(self):
        """تصدير الفاتورة إلى PDF"""
        try:
            if self.actions:
                path = self.actions.export_pdf_via_excel(self.invoice)
                QMessageBox.information(self, "تم", f"تم تصدير الفاتورة إلى PDF:\n{path}")
            else:
                QMessageBox.warning(self, "خطأ", "لا يمكن تصدير الفاتورة")
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"فشل في تصدير الفاتورة: {str(e)}")
    
    def _mark_paid(self):
        if self.actions:
            invoice_id = self.invoice.get("invoice_id")
            success = self.actions.mark_invoice_paid(invoice_id)
            if success:
                QMessageBox.information(self, "تم", "تم تسجيل الفاتورة كمدفوعة وتحديث رصيد العميل")
                
                # تحديث بيانات الفاتورة في النافذة الحالية
                self._refresh_invoice_data()
                
                # تحديث الجدول في الصفحة الرئيسية
                if hasattr(self.actions, 'main_window') and hasattr(self.actions.main_window, 'invoices'):
                    self.actions.main_window.invoices.refresh()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في تحديث حالة الفاتورة")
    
    def _refresh_invoice_data(self):
        """تحديث بيانات الفاتورة في النافذة الحالية"""
        try:
            # الحصول على بيانات الفاتورة المحدثة من قاعدة البيانات
            updated_invoice = None
            invoices = self.actions.list_invoices()
            for inv in invoices:
                if inv.get("invoice_id") == self.invoice.get("invoice_id"):
                    updated_invoice = inv
                    break
            
            if updated_invoice:
                # تحديث بيانات الفاتورة
                self.invoice = updated_invoice
                
                # تحديث العناصر مباشرة بدلاً من إعادة بناء النافذة
                self._update_display_elements()
        except Exception as e:
            print(f"خطأ في تحديث بيانات الفاتورة: {e}")
    
    def _update_display_elements(self):
        """تحديث عناصر العرض مباشرة"""
        try:
            # تحديث المبالغ
            total = self.invoice.get('total', 0)
            paid_amount = self.invoice.get('paid_amount', 0)
            remaining_amount = self.invoice.get('remaining_amount', total)
            
            # البحث عن العناصر وتحديثها
            for i in range(self.layout().count()):
                item = self.layout().itemAt(i)
                if item and item.widget():
                    widget = item.widget()
                    if isinstance(widget, QLabel):
                        text = widget.text()
                        if "المبلغ المدفوع:" in text:
                            widget.setText(f"المبلغ المدفوع: {paid_amount:.2f} جنيه")
                            if paid_amount > 0:
                                widget.setStyleSheet("font-weight: bold; font-size: 12pt; color: #27AE60;")
                        elif "المبلغ المتبقي:" in text:
                            widget.setText(f"المبلغ المتبقي: {remaining_amount:.2f} جنيه")
                            if remaining_amount > 0:
                                widget.setStyleSheet("font-weight: bold; font-size: 12pt; color: #E74C3C;")
                            else:
                                widget.setStyleSheet("font-weight: bold; font-size: 12pt; color: #27AE60;")
        except Exception as e:
            print(f"خطأ في تحديث عناصر العرض: {e}")
    
