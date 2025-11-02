# -*- coding: utf-8 -*-
"""
إعدادات متقدمة لنظام إدارة الوارد والصادر
"""

import os
import json
from datetime import datetime

class AdvancedConfig:
    # إعدادات التطبيق
    APP_NAME = "نظام إدارة الوارد والصادر"
    VERSION = "1.0.0"
    DEVELOPER = "معتز علي"
    SUPPORT_EMAIL = "support@mutazali.com"
    WEBSITE = "https://mutazali12.github.io/almo7asep/"
    
    # إعدادات قاعدة البيانات
    DB_NAME = "incoming_outgoing.db"
    DB_BACKUP_DIR = "backups"
    DB_BACKUP_INTERVAL = 7  # أيام
    
    # إعدادات الواجهة
    THEME = "blue"
    LANGUAGE = "ar"
    FONT_FAMILY = "Arial"
    FONT_SIZE = 12
    DIRECTION = "rtl"
    
    # إعدادات التقارير
    REPORT_FORMAT = "pdf"  # pdf, docx, xlsx
    AUTO_GENERATE_REPORTS = True
    REPORT_SAVE_PATH = "reports"
    
    # إعدادات الأمان
    ENABLE_BACKUP = True
    ENABLE_LOGS = True
    MAX_LOGIN_ATTEMPTS = 3
    
    # إعدادات النظام
    AUTO_UPDATE = False
    ENABLE_NOTIFICATIONS = True
    MAX_RECORDS_PER_PAGE = 100
    
    # الألوان
    COLORS = {
        'primary': '#2E86AB',
        'secondary': '#A23B72', 
        'success': '#28A745',
        'warning': '#FFC107',
        'danger': '#DC3545',
        'info': '#17A2B8',
        'light': '#F8F9FA',
        'dark': '#343A40'
    }
    
    @classmethod
    def get_config_path(cls):
        """الحصول على مسار ملف الإعدادات"""
        return os.path.join(os.getcwd(), "config.json")
    
    @classmethod
    def save_config(cls):
        """حفظ الإعدادات في ملف"""
        config_data = {
            'app_name': cls.APP_NAME,
            'version': cls.VERSION,
            'database': {
                'name': cls.DB_NAME,
                'backup_dir': cls.DB_BACKUP_DIR
            },
            'ui': {
                'theme': cls.THEME,
                'language': cls.LANGUAGE,
                'font_family': cls.FONT_FAMILY
            },
            'reports': {
                'format': cls.REPORT_FORMAT,
                'auto_generate': cls.AUTO_GENERATE_REPORTS
            }
        }
        
        try:
            with open(cls.get_config_path(), 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"خطأ في حفظ الإعدادات: {e}")
            return False
    
    @classmethod
    def load_config(cls):
        """تحميل الإعدادات من ملف"""
        config_path = cls.get_config_path()
        if not os.path.exists(config_path):
            cls.save_config()  # إنشاء ملف إعدادات افتراضي
            return True
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # تحديث الإعدادات من الملف
            cls.APP_NAME = config_data.get('app_name', cls.APP_NAME)
            cls.VERSION = config_data.get('version', cls.VERSION)
            
            # إعدادات قاعدة البيانات
            db_config = config_data.get('database', {})
            cls.DB_NAME = db_config.get('name', cls.DB_NAME)
            cls.DB_BACKUP_DIR = db_config.get('backup_dir', cls.DB_BACKUP_DIR)
            
            # إعدادات الواجهة
            ui_config = config_data.get('ui', {})
            cls.THEME = ui_config.get('theme', cls.THEME)
            cls.LANGUAGE = ui_config.get('language', cls.LANGUAGE)
            cls.FONT_FAMILY = ui_config.get('font_family', cls.FONT_FAMILY)
            
            return True
        except Exception as e:
            print(f"خطأ في تحميل الإعدادات: {e}")
            return False
    
    @classmethod
    def create_backup(cls):
        """إنشاء نسخة احتياطية"""
        if not cls.ENABLE_BACKUP:
            return False
        
        try:
            import shutil
            from datetime import datetime
            
            if not os.path.exists(cls.DB_BACKUP_DIR):
                os.makedirs(cls.DB_BACKUP_DIR)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}.db"
            backup_path = os.path.join(cls.DB_BACKUP_DIR, backup_name)
            
            shutil.copy2(cls.DB_NAME, backup_path)
            
            # حذف النسخ القديمة
            cls.clean_old_backups()
            
            return True
        except Exception as e:
            print(f"خطأ في إنشاء النسخة الاحتياطية: {e}")
            return False
    
    @classmethod
    def clean_old_backups(cls):
        """حذف النسخ الاحتياطية القديمة"""
        try:
            if not os.path.exists(cls.DB_BACKUP_DIR):
                return
            
            backups = []
            for file in os.listdir(cls.DB_BACKUP_DIR):
                if file.startswith("backup_") and file.endswith(".db"):
                    file_path = os.path.join(cls.DB_BACKUP_DIR, file)
                    mod_time = os.path.getmtime(file_path)
                    backups.append((file_path, mod_time))
            
            # ترتيب حسب التاريخ (الأقدم أولاً)
            backups.sort(key=lambda x: x[1])
            
            # الاحتفاظ بـ 5 نسخ فقط
            while len(backups) > 5:
                old_backup = backups.pop(0)
                os.remove(old_backup[0])
                
        except Exception as e:
            print(f"خطأ في تنظيف النسخ الاحتياطية: {e}")

# تحميل الإعدادات تلقائياً
AdvancedConfig.load_config()
