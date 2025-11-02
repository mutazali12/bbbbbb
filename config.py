# -*- coding: utf-8 -*-
import os

class Config:
    """إعدادات البرنامج الرئيسية"""
    
    # ------------------------------------
    # إعدادات التطبيق ونظام الملفات
    # ------------------------------------
    DB_NAME = "incoming_outgoing.db"
    APP_TITLE = "منظومة تسجيل الوارد والصادر المتقدمة"
    VERSION = "2.0.0"
    DEVELOPER = "معتز علي"
    
    # مسارات المجلدات
    DOCUMENTS_DIR = "documents"  # لحفظ المرفقات
    REPORTS_DIR = "reports"      # لحفظ التقارير
    BACKUPS_DIR = "backups"      # لحفظ النسخ الاحتياطية
    
    # ------------------------------------
    # إعدادات الواجهة (UI/UX)
    # ------------------------------------
    
    # ثيم ttkthemes المفضل لتطبيق Tkinter (يتطلب تثبيت مكتبة ttkthemes)
    # يمكن التغيير إلى 'arc', 'breeze', 'alt', 'clam', 'classic', 'default', 'xpnative'
    THEME_NAME = "breeze" 
    
    # خطوط الطباعة/العرض
    FONT_FAMILY = "Arial"
    FONT_SIZE = 12
    
    # اتجاه النص في الإدخالات
    TEXT_DIRECTION = "right" 
    
    # ------------------------------------
    # لوحة الألوان (Palette)
    # ------------------------------------
    
    COLOR_PRIMARY = "#007BFF"    # أزرق - للمناطق الرئيسية والأزرار
    COLOR_SECONDARY = "#6C757D"  # رمادي - للأزرار الثانوية
    COLOR_SUCCESS = "#28A745"    # أخضر - للحفظ والنجاح
    COLOR_WARNING = "#FFC107"    # أصفر - للتعديل والتنبيه
    COLOR_DANGER = "#DC3545"     # أحمر - للحذف والخطر
    COLOR_INFO = "#17A2B8"       # سماوي - للمعلومات
    COLOR_LIGHT = "#F8F9FA"      # فاتح جداً - لخلفية النوافذ
    COLOR_DARK = "#343A40"       # داكن - شريط الحالة والقوائم
    
    @classmethod
    def setup_directories(cls):
        """إنشاء المجلدات اللازمة إذا لم تكن موجودة"""
        for directory in [cls.DOCUMENTS_DIR, cls.REPORTS_DIR, cls.BACKUPS_DIR]:
            if not os.path.exists(directory):
                os.makedirs(directory)

# تفعيل إنشاء المجلدات عند استيراد الملف لأول مرة
Config.setup_directories()