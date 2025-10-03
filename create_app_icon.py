#!/usr/bin/env python3
"""
إنشاء أيقونة مفتاح عربية للبرنامج
"""

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap, QPainter, QFont, QColor, QPen, QBrush
from PySide6.QtCore import Qt
import sys

def create_key_icon():
    """إنشاء أيقونة مفتاح عربية"""
    
    # إنشاء pixmap بحجم 64x64
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    
    # إنشاء painter
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    
    # ألوان عربية جميلة
    gold_color = QColor(218, 165, 32)  # ذهبي
    dark_gold = QColor(184, 134, 11)   # ذهبي داكن
    
    # رسم خلفية دائرية
    painter.setBrush(QBrush(gold_color))
    painter.setPen(QPen(dark_gold, 2))
    painter.drawEllipse(4, 4, 56, 56)
    
    # رسم المفتاح
    painter.setPen(QPen(QColor(139, 69, 19), 4))  # بني داكن
    
    # جسم المفتاح (الجزء الطويل)
    painter.drawLine(20, 32, 45, 32)
    
    # رأس المفتاح (دائرة)
    painter.setBrush(QBrush(Qt.transparent))
    painter.setPen(QPen(QColor(139, 69, 19), 3))
    painter.drawEllipse(12, 24, 16, 16)
    
    # أسنان المفتاح
    painter.setPen(QPen(QColor(139, 69, 19), 3))
    painter.drawLine(45, 32, 45, 28)  # سن علوي
    painter.drawLine(45, 32, 45, 36)  # سن سفلي
    painter.drawLine(40, 32, 40, 30)  # سن صغير
    
    painter.end()
    
    return pixmap

def create_text_icon():
    """إنشاء أيقونة نصية بسيطة"""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    
    # خلفية دائرية زرقاء
    painter.setBrush(QBrush(QColor(0, 123, 255)))
    painter.setPen(QPen(QColor(0, 86, 179), 2))
    painter.drawEllipse(4, 4, 56, 56)
    
    # نص عربي
    font = QFont("Arial", 20, QFont.Bold)
    painter.setFont(font)
    painter.setPen(QPen(Qt.white))
    painter.drawText(pixmap.rect(), Qt.AlignCenter, "🔑")
    
    painter.end()
    return pixmap

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # إنشاء الأيقونات
    key_icon = create_key_icon()
    text_icon = create_text_icon()
    
    # حفظ الأيقونات
    key_icon.save("key_icon.png")
    text_icon.save("text_icon.png")
    
    print("✅ تم إنشاء الأيقونات:")
    print("   📁 key_icon.png - أيقونة مفتاح مرسومة")
    print("   📁 text_icon.png - أيقونة نصية بسيطة")
    
    app.quit()
