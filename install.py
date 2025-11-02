#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
برنامج تثبيت نظام إدارة الوارد والصادر
إصدار: 1.0
المطور: معتز علي
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """التحقق من إصدار بايثون"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 6):
        print("❌ خطأ: يحتاج النظام إلى Python 3.6 أو أعلى")
        print(f"الإصدار الحالي: {sys.version}")
        return False
    print(f"✅ إصدار بايثون مناسب: {sys.version}")
    return True

def install_requirements():
    """تثبيت المتطلبات"""
    print("\n📦 جاري تثبيت المتطلبات...")
    
    # قائمة المكتبات المطلوبة
    requirements = [
        "python-docx",
        "openpyxl", 
        "reportlab",
        "fpdf",
        "Pillow",
        "ttkthemes"
    ]
    
    for package in requirements:
        try:
            print(f"🔧 جاري تثبيت {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ تم تثبيت {package} بنجاح")
        except subprocess.CalledProcessError:
            print(f"⚠️  تحذير: فشل تثبيت {package}")
            print("   يمكن تشغيل النظام بدون هذه المكتبة")
    
    print("✅ اكتمل تثبيت المتطلبات")

def create_directories():
    """إنشاء المجلدات اللازمة"""
    print("\n📁 جاري إنشاء المجلدات...")
    
    directories = [
        "reports",
        "documents", 
        "backups",
        "exports",
        "logs"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ تم إنشاء مجلد: {directory}")
        else:
            print(f"📁 مجلد موجود مسبقاً: {directory}")

def create_shortcut():
    """إنشاء اختصار للتطبيق"""
    system = platform.system()
    
    if system == "Windows":
        create_windows_shortcut()
    elif system == "Linux":
        create_linux_shortcut()
    else:
        print(f"⚠️  نظام غير معروف: {system}")

def create_windows_shortcut():
    """إنشاء اختصار في Windows"""
    try:
        import winshell
        
        desktop = winshell.desktop()
        shortcut_path = os.path.join(desktop, "نظام الوارد والصادر.lnk")
        
        target = sys.executable
        wDir = os.getcwd()
        icon = os.path.join(wDir, "icon.ico")  # إذا كان هناك أيقونة
        
        with winshell.shortcut(shortcut_path) as shortcut:
            shortcut.path = target
            shortcut.arguments = "main.py"
            shortcut.working_directory = wDir
            shortcut.description = "نظام إدارة الوارد والصادر"
            if os.path.exists(icon):
                shortcut.icon_location = (icon, 0)
        
        print("✅ تم إنشاء اختصار على سطح المكتب")
    except ImportError:
        print("⚠️  لا يمكن إنشاء اختصار (winshell غير مثبت)")

def create_linux_shortcut():
    """إنشاء اختصار في Linux"""
    desktop_file = """[Desktop Entry]
Version=1.0
Type=Application
Name=نظام الوارد والصادر
Comment=نظام متكامل لإدارة المراسلات
Exec=python3 {}/main.py
Path={}
Icon=
Terminal=false
StartupNotify=true
Categories=Office;
""".format(os.getcwd(), os.getcwd())
    
    desktop_path = os.path.expanduser("~/Desktop/نظام_الوارد_والصادر.desktop")
    
    try:
        with open(desktop_path, "w", encoding="utf-8") as f:
            f.write(desktop_file)
        os.chmod(desktop_path, 0o755)
        print("✅ تم إنشاء اختصار على سطح المكتب")
    except Exception as e:
        print(f"⚠️  لا يمكن إنشاء اختصار: {e}")

def check_system():
    """فحص النظام"""
    print("🔍 جاري فحص النظام...")
    
    # فحص المساحة
    total, used, free = shutil.disk_usage("/")
    free_gb = free // (2**30)
    print(f"💾 المساحة الحرة: {free_gb} GB")
    
    if free_gb < 1:
        print("⚠️  تحذير: المساحة الحرة قليلة")
    
    # فحص الذاكرة
    memory = psutil.virtual_memory()
    memory_gb = memory.total // (2**30)
    print(f"🧠 الذاكرة: {memory_gb} GB")

def main():
    """الدالة الرئيسية"""
    print("=" * 50)
    print("🚀 برنامج تثبيت نظام إدارة الوارد والصادر")
    print("=" * 50)
    
    # التحقق من إصدار بايثون
    if not check_python_version():
        return
    
    try:
        # استيراد المكتبات اللازمة للفحص
        import shutil
        import psutil
        check_system()
    except ImportError:
        print("⚠️  بعض مكتبات الفحص غير مثبتة")
    
    # إنشاء المجلدات
    create_directories()
    
    # تثبيت المتطلبات (اختياري)
    response = input("\n❓ هل تريد تثبيت المكتبات الإضافية؟ (y/n): ")
    if response.lower() in ['y', 'yes', 'نعم']:
        install_requirements()
    
    # إنشاء اختصار
    response = input("\n❓ هل تريد إنشاء اختصار على سطح المكتب؟ (y/n): ")
    if response.lower() in ['y', 'yes', 'نعم']:
        create_shortcut()
    
    print("\n" + "=" * 50)
    print("✅ اكتمل التثبيت بنجاح!")
    print("\n📋 تعليمات التشغيل:")
    print("   تشغيل مباشر: python main.py")
    print("   أو انقر على الاختصار في سطح المكتب")
    print("\n🆘 للحصول على مساعدة:")
    print("   - راجع دليل المستخدم في قائمة المساعدة")
    print("   - زر 'حول البرنامج' للدعم الفني")
    print("=" * 50)

if __name__ == "__main__":
    main()
