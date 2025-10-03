#!/usr/bin/env python3
"""
نقطة دخول مستقلة للبرنامج (للاستخدام مع PyInstaller)
"""

import sys
import os
from pathlib import Path

# إضافة مجلد src إلى المسار
current_dir = Path(__file__).parent
src_path = current_dir / "src"
sys.path.insert(0, str(src_path))

# استيراد الوحدات
import db as db_layer
from ui import *
from main import Actions

def main():
    """الدالة الرئيسية للبرنامج"""
    app = QApplication(sys.argv)
    
    # تطبيق الستايل العربي
    app.setLayoutDirection(Qt.RightToLeft)
    
    # تحميل ملف الستايل
    style_file = current_dir / "src" / "style.qss"
    if style_file.exists():
        with open(style_file, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    
    # إنشاء كائن الإجراءات
    actions = Actions()
    
    # إنشاء نافذة تسجيل الدخول
    def start_main_window():
        main_window = MainWindow(actions)
        main_window.show()
        return main_window
    
    def on_login_success():
        login_page.hide()
        main_window = start_main_window()
        return main_window
    
    def on_login(password: str):
        if actions.verify_admin_password(password):
            on_login_success()
        else:
            QMessageBox.warning(None, "خطأ", "كلمة مرور خاطئة")
    
    # إنشاء نافذة تسجيل الدخول
    login_page = LoginPage(on_login)
    login_page.show()
    
    # تشغيل التطبيق
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
