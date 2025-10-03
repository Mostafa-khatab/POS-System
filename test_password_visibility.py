#!/usr/bin/env python3
"""
اختبار ميزة إظهار/إخفاء كلمة المرور
"""

import sys
import os
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget, QLineEdit, QPushButton, QHBoxLayout, QLabel

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class PasswordTestWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("اختبار إظهار كلمة المرور")
        self.setFixedSize(400, 200)
        
        layout = QVBoxLayout(self)
        
        # عنوان
        title = QLabel("اختبار ميزة إظهار/إخفاء كلمة المرور")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # حاوية كلمة المرور
        password_container = QWidget()
        password_layout = QHBoxLayout(password_container)
        password_layout.setContentsMargins(0, 0, 0, 0)
        
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        self.pass_edit.setPlaceholderText("اكتب كلمة مرور للاختبار...")
        self.pass_edit.setStyleSheet("padding: 8px; font-size: 14px;")
        
        # زر إظهار/إخفاء كلمة المرور
        self.show_password_btn = QPushButton("👁")
        self.show_password_btn.setFixedSize(40, 40)
        self.show_password_btn.setStyleSheet("""
            QPushButton {
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: #f8f9fa;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #e9ecef;
            }
            QPushButton:pressed {
                background-color: #dee2e6;
            }
        """)
        self.show_password_btn.clicked.connect(self._toggle_password_visibility)
        self.password_visible = False
        
        password_layout.addWidget(self.pass_edit)
        password_layout.addWidget(self.show_password_btn)
        
        layout.addWidget(password_container)
        
        # معلومات
        info = QLabel("💡 اضغط على أيقونة العين لإظهار/إخفاء كلمة المرور")
        info.setStyleSheet("color: #666; font-size: 12px; margin: 10px;")
        layout.addWidget(info)
        
        # زر اختبار
        test_btn = QPushButton("اختبار كلمة المرور")
        test_btn.clicked.connect(self._test_password)
        test_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        layout.addWidget(test_btn)
        
        # نتيجة الاختبار
        self.result_label = QLabel("")
        self.result_label.setStyleSheet("margin: 10px; padding: 5px;")
        layout.addWidget(self.result_label)
    
    def _toggle_password_visibility(self):
        """تبديل إظهار/إخفاء كلمة المرور"""
        if self.password_visible:
            self.pass_edit.setEchoMode(QLineEdit.Password)
            self.show_password_btn.setText("👁")
            self.password_visible = False
            self.result_label.setText("🔒 كلمة المرور مخفية")
            self.result_label.setStyleSheet("color: #dc3545; margin: 10px; padding: 5px;")
        else:
            self.pass_edit.setEchoMode(QLineEdit.Normal)
            self.show_password_btn.setText("🙈")
            self.password_visible = True
            self.result_label.setText("👁 كلمة المرور ظاهرة")
            self.result_label.setStyleSheet("color: #28a745; margin: 10px; padding: 5px;")
    
    def _test_password(self):
        """اختبار كلمة المرور"""
        password = self.pass_edit.text()
        if password:
            self.result_label.setText(f"✅ كلمة المرور المدخلة: {password}")
            self.result_label.setStyleSheet("color: #007bff; margin: 10px; padding: 5px;")
        else:
            self.result_label.setText("⚠️ لم يتم إدخال كلمة مرور")
            self.result_label.setStyleSheet("color: #ffc107; margin: 10px; padding: 5px;")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # تطبيق ستايل عربي
    app.setStyleSheet("""
        QWidget {
            font-family: 'Segoe UI', 'Tahoma', sans-serif;
            direction: rtl;
        }
        QLabel {
            text-align: center;
        }
    """)
    
    widget = PasswordTestWidget()
    widget.show()
    
    print("🧪 اختبار ميزة إظهار/إخفاء كلمة المرور")
    print("=" * 40)
    print("✅ تم فتح نافذة الاختبار")
    print("📋 الميزات المتاحة:")
    print("   👁 اضغط على أيقونة العين لإظهار كلمة المرور")
    print("   🙈 اضغط مرة أخرى لإخفاء كلمة المرور")
    print("   🔍 اضغط 'اختبار كلمة المرور' لعرض النص المدخل")
    
    sys.exit(app.exec())
