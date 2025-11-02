# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from ttkthemes import ThemedTk # استيراد ThemedTk
from config import Config
from database import Database

# استيراد جميع الواجهات الفرعية (سيتم افتراض وجودها بعد إعادة كتابتها)
from gui_employees import EmployeesWindow
from gui_types import TypesWindow
from gui_departments import DepartmentsWindow
from gui_incoming import IncomingWindow
from gui_outgoing import OutgoingWindow
from gui_reports import ReportsWindow
from about import AboutWindow
# نحتاج أيضاً إلى دالة النسخ الاحتياطي من config_advanced.py القديم
from config_advanced import AdvancedConfig # سنعتمد مؤقتاً على هذه الكلاس لعملية النسخ الاحتياطي


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title(Config.APP_TITLE)
        self.root.geometry("1000x800")
        
        # يجب أن يكون حجم النافذة قابلاً للتعديل لاستيعاب لوحة المعلومات
        # self.root.resizable(False, False) # تم التعليق لإتاحة التعديل
        
        self.db = Database()
        
        # ربط حدث الإغلاق بنافذة خاصة (Exit confirmation)
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)
        
        self.create_menu_bar()
        self.create_widgets()
        
        # تشغيل فحص وإحصائيات لوحة المعلومات
        self.update_dashboard()
        
    def create_menu_bar(self):
        # شريط القوائم العلوي
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # ==================================
        # 1. قائمة ملف (File)
        # ==================================
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="🔄 نسخ احتياطي الآن", command=self.create_backup)
        file_menu.add_command(label="📂 فتح مجلد المرفقات", command=self.open_documents_folder)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 خروج", command=self.exit_app)
        menubar.add_cascade(label="ملف", menu=file_menu)
        
        # ==================================
        # 2. قائمة الإعدادات (Settings)
        # ==================================
        settings_menu = tk.Menu(menubar, tearoff=0)
        settings_menu.add_command(label="👤 إدارة الموظفين", command=self.open_employees)
        
        # قائمة فرعية لأنواع المراسلات
        types_submenu = tk.Menu(settings_menu, tearoff=0)
        types_submenu.add_command(label="الوثائق الواردة", command=lambda: self.open_types('incoming'))
        types_submenu.add_command(label="الوثائق الصادرة", command=lambda: self.open_types('outgoing'))
        settings_menu.add_cascade(label="📚 إدارة الأنواع", menu=types_submenu)
        
        # قائمة فرعية للجهات
        dept_submenu = tk.Menu(settings_menu, tearoff=0)
        dept_submenu.add_command(label="جهات الوارد", command=lambda: self.open_departments('sources'))
        dept_submenu.add_command(label="جهات الصادر", command=lambda: self.open_departments('destinations'))
        dept_submenu.add_command(label="الاختصاصات", command=lambda: self.open_departments('specializations'))
        settings_menu.add_cascade(label="🏭 إدارة الجهات", menu=dept_submenu)

        menubar.add_cascade(label="الإعدادات", menu=settings_menu)
        
        # ==================================
        # 3. قائمة المراسلات (Documents)
        # ==================================
        docs_menu = tk.Menu(menubar, tearoff=0)
        docs_menu.add_command(label="📥 تسجيل وارد جديد", command=lambda: self.open_incoming(search=False))
        docs_menu.add_command(label="📤 تسجيل صادر جديد", command=lambda: self.open_outgoing(search=False))
        docs_menu.add_separator()
        docs_menu.add_command(label="🔎 بحث في الوارد", command=lambda: self.open_incoming(search=True))
        docs_menu.add_command(label="🔎 بحث في الصادر", command=lambda: self.open_outgoing(search=True))
        menubar.add_cascade(label="المراسلات", menu=docs_menu)
        
        # ==================================
        # 4. قائمة التقارير (Reports)
        # ==================================
        reports_menu = tk.Menu(menubar, tearoff=0)
        reports_menu.add_command(label="📄 التقرير اليومي", command=lambda: self.open_reports('daily'))
        reports_menu.add_command(label="📅 التقرير الشهري", command=lambda: self.open_reports('monthly'))
        reports_menu.add_command(label="👤 تقرير الموظفين", command=lambda: self.open_reports('employees'))
        reports_menu.add_separator()
        reports_menu.add_command(label="📊 تقرير مخصص", command=lambda: self.open_reports('custom'))
        menubar.add_cascade(label="التقارير", menu=reports_menu)
        
        # ==================================
        # 5. قائمة المساعدة (Help)
        # ==================================
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="❓ دليل الاستخدام", command=self.show_help)
        help_menu.add_separator()
        help_menu.add_command(label="ℹ️ حول البرنامج", command=self.open_about)
        menubar.add_cascade(label="مساعدة", menu=help_menu)

    def create_widgets(self):
        """إنشاء إطارات لوحة المعلومات والإحصائيات"""
        # الإطار الرئيسي للعرض
        main_frame = ttk.Frame(self.root, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان لوحة المعلومات
        ttk.Label(
            main_frame,
            text=f"أهلاً بك في {Config.APP_TITLE}",
            font=(Config.FONT_FAMILY, 18, "bold"),
            foreground=Config.COLOR_PRIMARY
        ).pack(pady=10, anchor='e')
        
        # ------------------------------------
        # لوحة معلومات الإحصائيات (Dashboard)
        # ------------------------------------
        
        dashboard_frame = ttk.Frame(main_frame)
        dashboard_frame.pack(pady=20, fill=tk.X)
        
        # إنشاء 4 بطاقات إحصائية
        self.stats_cards = []
        labels = [
            "عدد الوارد الكلي", 
            "عدد الصادر الكلي", 
            "آخر شهر (وارد)", 
            "عدد الموظفين"
        ]
        
        # ترتيب البطاقات من اليمين إلى اليسار (عكسي)
        for i, label in enumerate(reversed(labels)):
            card = self._create_stat_card(dashboard_frame, label)
            card.pack(side=tk.RIGHT, padx=10, fill=tk.X, expand=True)
            self.stats_cards.append(card)
            
        self.stats_cards.reverse() # إعادة الترتيب ليصبح مطابقاً لترتيب labels
            
        # ------------------------------------
        # شريط الحالة (Footer)
        # ------------------------------------
        status_frame = tk.Frame(self.root, bg=Config.COLOR_DARK, height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_frame,
            text=f"الإصدار: {Config.VERSION} | المطور: {Config.DEVELOPER}",
            font=(Config.FONT_FAMILY, 10),
            fg="white",
            bg=Config.COLOR_DARK
        )
        self.status_label.pack(side=tk.RIGHT, padx=10)
    
    def _create_stat_card(self, parent, label):
        """دالة مساعدة لإنشاء بطاقة إحصائية"""
        card_frame = ttk.Frame(parent, padding="15", relief=tk.RAISED, borderwidth=1)
        
        # العنوان
        ttk.Label(
            card_frame, 
            text=label, 
            font=(Config.FONT_FAMILY, 11, "bold"),
        ).pack(pady=5, anchor='e')
        
        # القيمة (سيتم تحديثها ديناميكياً)
        value_var = tk.StringVar(value="جاري التحميل...")
        value_label = ttk.Label(
            card_frame, 
            textvariable=value_var,
            font=(Config.FONT_FAMILY, 24, "bold"),
            foreground=Config.COLOR_SUCCESS
        )
        value_label.pack(anchor='e')
        
        card_frame.value_var = value_var
        return card_frame

    def update_dashboard(self):
        """تحديث بيانات لوحة المعلومات بالإحصائيات من قاعدة البيانات"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # 1. عدد الوارد الكلي
            cursor.execute("SELECT COUNT(*) FROM incoming_documents")
            total_incoming = cursor.fetchone()[0]
            
            # 2. عدد الصادر الكلي
            cursor.execute("SELECT COUNT(*) FROM outgoing_documents")
            total_outgoing = cursor.fetchone()[0]
            
            # 3. وارد آخر 30 يوم
            from datetime import datetime, timedelta
            thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            cursor.execute("SELECT COUNT(*) FROM incoming_documents WHERE date >= ?", (thirty_days_ago,))
            incoming_last_month = cursor.fetchone()[0]
            
            # 4. عدد الموظفين
            cursor.execute("SELECT COUNT(*) FROM employees WHERE end_date IS NULL OR end_date = ''")
            total_employees = cursor.fetchone()[0]
            
            # تحديث الواجهة
            self.stats_cards[0].value_var.set(str(total_incoming))
            self.stats_cards[1].value_var.set(str(total_outgoing))
            self.stats_cards[2].value_var.set(str(incoming_last_month))
            self.stats_cards[3].value_var.set(str(total_employees))
            
        except sqlite3.OperationalError as e:
            # يحدث هذا إذا لم يتم إنشاء الجداول بعد
            self.status_label.config(text=f"⚠️ خطأ: {e}. يرجى التحقق من قاعدة البيانات.", fg="yellow")
            messagebox.showerror("خطأ في قاعدة البيانات", "فشل تحميل الإحصائيات. تأكد من تهيئة الجداول.")
        except Exception as e:
             self.status_label.config(text=f"⚠️ خطأ غير متوقع في لوحة التحكم: {e}", fg="yellow")
        finally:
            if conn:
                conn.close()
        
        # جدولة التحديث التلقائي كل دقيقة
        self.root.after(60000, self.update_dashboard)

    # ==================================
    # دوال فتح النوافذ الفرعية
    # ==================================
    
    # دوال فتح النوافذ الفرعية (كما كانت في الملف الأصلي، مع افتراض أن الدوال الجديدة ستستخدم ttkthemes)
    def open_employees(self):
        EmployeesWindow(self.root)
    
    def open_types(self, doc_type):
        TypesWindow(self.root, doc_type)
    
    def open_departments(self, dept_type):
        DepartmentsWindow(self.root, dept_type)
    
    def open_incoming(self, search=False):
        IncomingWindow(self.root, search_mode=search)
    
    def open_outgoing(self, search=False):
        OutgoingWindow(self.root, search_mode=search)
    
    def open_reports(self, report_type="daily"):
        ReportsWindow(self.root, report_type)
    
    def open_about(self):
        AboutWindow(self.root)
        
    def open_documents_folder(self):
        """فتح مجلد المرفقات"""
        try:
            import webbrowser
            webbrowser.open(Config.DOCUMENTS_DIR)
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل فتح مجلد المرفقات: {e}")

    # ==================================
    # دوال النظام المساعدة
    # ==================================
    
    def create_backup(self):
        """إنشاء نسخة احتياطية يدوياً"""
        if AdvancedConfig.create_backup(): # الاعتماد على دالة النسخ الاحتياطي الموجودة في config_advanced
            messagebox.showinfo("نجاح", "✅ تم إنشاء نسخة احتياطية بنجاح.")
        else:
            messagebox.showerror("خطأ", "❌ فشل إنشاء النسخة الاحتياطية. تحقق من الصلاحيات.")

    def show_help(self):
        messagebox.showinfo(
            "دليل الاستخدام السريع", 
            "**دليل الاستخدام المتقدم:**\n\n1. الإعدادات: ابدأ بتسجيل الموظفين والجهات.\n2. التسجيل: استخدم 'تسجيل وارد/صادر' لإضافة المراسلات.\n3. المرفقات: استخدم زر 'إضافة مرفق' لربط ملف رقمي بالوثيقة.\n4. التقارير: استخدم قائمة التقارير لطباعة أو تصدير التقارير الإحصائية."
        )
    
    def exit_app(self):
        """تأكيد الخروج من التطبيق"""
        if messagebox.askyesno("تأكيد الخروج", "هل أنت متأكد من رغبتك في إغلاق البرنامج؟"):
            self.root.destroy()
            
    # الدالة الرئيسية التي تشغل التطبيق
def main():
    # استخدام ThemedTk لتطبيق الثيم المحدد في config.py
    root = ThemedTk(theme=Config.THEME_NAME) 
    # تطبيق الاتجاه من اليمين لليسار عالمياً (إذا كان الثيم لا يدعم ذلك مباشرة)
    # ملاحظة: بعض ثيمات ttkthemes تدعم RTL جزئياً
    root.option_add('*tearOff', tk.FALSE) # إزالة الخطوط المنقطة من القوائم
    
    app = MainWindow(root)
    root.mainloop()

# ملاحظة مهمة: يجب التأكد من تعديل ملف main.py لاستخدام الدالة main() أعلاه
# إذا كان التطبيق سيُشغل مباشرة من main.py.


# ==================================
# التعديل المقترح لـ main.py
# ==================================
# يجب تحديث ملف main.py ليصبح بالشكل التالي:

# الملف: main.py
'''
# from gui_main import MainWindow # لم تعد تستخدم
# from config import Config # لم تعد تستخدم
from gui_main import main # استيراد الدالة main التي تستخدم ThemedTk

if __name__ == "__main__":
    main()
'''