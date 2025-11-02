#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
برنامج تشغيل نظام إدارة الوارد والصادر
"""

import os
import sys
import subprocess

def check_environment():
    """التحقق من بيئة التشغيل"""
    print("🔍 جاري فحص بيئة التشغيل...")
    
    # التحقق من وجود الملفات الأساسية
    required_files = [
        "main.py",
        "database.py", 
        "gui_main.py",
        "config.py"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ ملفات مفقودة:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ جميع الملفات الأساسية موجودة")
    return True

def setup_environment():
    """إعداد بيئة التشغيل"""
    print("\n⚙️  جاري إعداد بيئة التشغيل...")
    
    # إنشاء المجلدات اللازمة
    folders = ["reports", "documents", "backups", "logs"]
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"✅ تم إنشاء مجلد: {folder}")
    
    # التحقق من صلاحيات الكتابة
    try:
        test_file = "test_write.tmp"
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        print("✅ صلاحيات الكتابة سليمة")
    except:
        print("❌ خطأ في صلاحيات الكتابة")
        return False
    
    return True

def run_application():
    """تشغيل التطبيق الرئيسي"""
    print("\n🚀 جاري تشغيل النظام...")
    
    try:
        # استيراد وتشغيل التطبيق
        from main import main
        main()
    except ImportError as e:
        print(f"❌ خطأ في استيراد التطبيق: {e}")
        print("📋 تأكد من وجود جميع الملفات المطلوبة")
        input("اضغط Enter للإغلاق...")
    except Exception as e:
        print(f"❌ خطأ غير متوقع: {e}")
        input("اضغط Enter للإغلاق...")

def main():
    """الدالة الرئيسية"""
    print("=" * 60)
    print("         نظام إدارة الوارد والصادر - الإصدار 1.0")
    print("=" * 60)
    
    # التحقق من بيئة التشغيل
    if not check_environment():
        print("\n❌ لا يمكن تشغيل النظام بسبب أخطاء في البيئة")
        input("اضغط Enter للإغلاق...")
        return
    
    # إعداد البيئة
    if not setup_environment():
        print("\n❌ فشل في إعداد بيئة التشغيل")
        input("اضغط Enter للإغلاق...")
        return
    
    # تشغيل التطبيق
    run_application()

if __name__ == "__main__":
    main()
