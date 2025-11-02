# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import database
from config import Config
import os
# ملاحظة: سنحتاج مكتبات إضافية مثل reportlab أو openpyxl أو python-docx للتصدير الفعلي.

class ReportsWindow:
    def __init__(self, parent, report_type="daily"):
        self.parent = parent
        self.report_type = report_type
        self.window = tk.Toplevel(parent)
        
        self.window.title(f"تقارير النظام - {self.get_report_title()}")
        self.window.geometry("1200x700")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.db = database.Database()
        self.create_widgets()
        
        self.set_default_dates()
        self.generate_report()
        
    def get_report_title(self):
        """إرجاع عنوان التقرير المناسب"""
        titles = {
            "daily": "اليومي",
            "weekly": "الأسبوعي",
            "monthly": "الشهري",
            "employees": "حركة الموظفين",
        }
        return titles.get(self.report_type, "العام")

    def set_default_dates(self):
        """تعيين التواريخ الافتراضية حسب نوع التقرير"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        if self.report_type == "daily":
            from_date = today
            to_date = today
        elif self.report_type == "weekly":
            # بداية ونهاية الأسبوع (نفترض الأسبوع يبدأ الأحد)
            start_of_week = datetime.now() - timedelta(days=datetime.now().weekday() + 1)
            from_date = start_of_week.strftime("%Y-%m-%d")
            to_date = today
        elif self.report_type == "monthly":
            # بداية الشهر الحالي
            from_date = datetime.now().strftime("%Y-%m-01")
            to_date = today
        else: # employees or default
            from_date = datetime.now().strftime("%Y-%m-01")
            to_date = today
            
        self.from_date_entry.delete(0, tk.END)
        self.from_date_entry.insert(0, from_date)
        self.to_date_entry.delete(0, tk.END)
        self.to_date_entry.insert(0, to_date)
    
    def create_widgets(self):
        # الإطار الرئيسي للعرض
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # -------------------
        # عنوان الشاشة
        # -------------------
        title_label = ttk.Label(
            main_frame, 
            text=f"تقرير: {self.get_report_title()}", 
            font=(Config.FONT_FAMILY, 18, "bold"),
            foreground=Config.COLOR_PRIMARY
        )
        title_label.pack(pady=10, anchor='e')
        
        # -------------------
        # إطار التحكم بالتواريخ والأزرار
        # -------------------
        control_frame = ttk.Frame(main_frame, padding="5")
        control_frame.pack(fill=tk.X, pady=10)
        
        # حقول التاريخ (RTL layout)
        ttk.Label(control_frame, text="تاريخ البدء:").pack(side=tk.RIGHT, padx=5)
        self.from_date_entry = ttk.Entry(control_frame, width=15, justify='right')
        self.from_date_entry.pack(side=tk.RIGHT, padx=10)
        
        ttk.Label(control_frame, text="تاريخ الانتهاء:").pack(side=tk.RIGHT, padx=5)
        self.to_date_entry = ttk.Entry(control_frame, width=15, justify='right')
        self.to_date_entry.pack(side=tk.RIGHT, padx=10)
        
        # زر توليد التقرير
        ttk.Button(control_frame, text="📊 توليد التقرير", command=self.generate_report).pack(side=tk.RIGHT, padx=20)
        
        # أزرار الإجراءات
        ttk.Button(control_frame, text="🖨 طباعة التقرير", command=self.print_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="📤 تصدير إلى Excel", command=lambda: self.export_report("xlsx")).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="📄 تصدير إلى PDF", command=lambda: self.export_report("pdf")).pack(side=tk.LEFT, padx=5)
        
        # -------------------
        # جدول عرض البيانات
        # -------------------
        
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Scrollbar
        scrollbar_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar_y.pack(side=tk.LEFT, fill=tk.Y)
        scrollbar_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        columns = ("ID", "doc_type", "register_number", "date", "title", "source_destination", "specialization_name", "employee_name")
        self.tree = ttk.Treeview(
            tree_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        # تحديد أسماء الأعمدة واتجاه النص (RTL)
        self.tree.heading("doc_type", text="النوع")
        self.tree.heading("register_number", text="رقم التسجيل")
        self.tree.heading("date", text="التاريخ")
        self.tree.heading("title", text="العنوان")
        self.tree.heading("source_destination", text="الجهة")
        self.tree.heading("specialization_name", text="الاختصاص")
        self.tree.heading("employee_name", text="الموظف")
        self.tree.heading("ID", text="ID")
        
        # تعديل عرض الأعمدة
        self.tree.column("ID", width=0, stretch=tk.NO) # إخفاء الـ ID
        self.tree.column("doc_type", width=100, anchor='center')
        self.tree.column("register_number", width=100, anchor='center')
        self.tree.column("date", width=100, anchor='center')
        self.tree.column("title", width=350, anchor='e')
        self.tree.column("source_destination", width=150, anchor='e')
        self.tree.column("specialization_name", width=150, anchor='e')
        self.tree.column("employee_name", width=150, anchor='e')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        # إعداد Tag لتلوين العناوين/المجموعات
        self.tree.tag_configure('group', background=Config.COLOR_LIGHT, font=(Config.FONT_FAMILY, 10, 'bold'))

    # -------------------
    # وظائف توليد التقارير
    # -------------------

    def generate_report(self):
        """توليد التقرير الرئيسي بناءً على النوع المحدد"""
        
        from_date_str = self.from_date_entry.get().strip()
        to_date_str = self.to_date_entry.get().strip()
        
        if not from_date_str or not to_date_str:
            messagebox.showwarning("تحذير", "يرجى تحديد فترة زمنية صالحة.")
            return

        # مسح البيانات القديمة
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            # التحقق من صحة التواريخ
            datetime.strptime(from_date_str, "%Y-%m-%d")
            datetime.strptime(to_date_str, "%Y-%m-%d")

            if self.report_type in ["daily", "weekly", "monthly"]:
                self._fetch_general_report(from_date_str, to_date_str)
            elif self.report_type == "employees":
                self._fetch_employee_report(from_date_str, to_date_str)

        except ValueError:
            messagebox.showerror("خطأ", "صيغة التاريخ غير صحيحة. يرجى استخدام الصيغة YYYY-MM-DD.")
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء توليد التقرير: {e}")
            
    def _fetch_general_report(self, from_date, to_date):
        """جلب الوارد والصادر وتجميعهما وعرضهما حسب التاريخ"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # 1. جلب بيانات الوارد
        incoming_query = f"""
            SELECT 
                i.id, 
                'وارد' AS doc_type,
                i.register_number,
                i.date,
                i.title,
                s.source_name AS source_destination,
                spec.specialization_name,
                emp.name AS employee_name
            FROM incoming_documents i
            LEFT JOIN incoming_sources s ON i.source_id = s.id
            LEFT JOIN specializations spec ON i.specialization_id = spec.id
            LEFT JOIN employees emp ON i.employee_id = emp.id
            WHERE i.date BETWEEN '{from_date}' AND '{to_date}'
        """
        
        # 2. جلب بيانات الصادر
        outgoing_query = f"""
            SELECT 
                o.id, 
                'صادر' AS doc_type,
                o.register_number,
                o.date,
                o.title,
                d.destination_name AS source_destination,
                spec.specialization_name,
                emp.name AS employee_name
            FROM outgoing_documents o
            LEFT JOIN outgoing_destinations d ON o.destination_id = d.id
            LEFT JOIN specializations spec ON o.specialization_id = spec.id
            LEFT JOIN employees emp ON o.employee_id = emp.id
            WHERE o.date BETWEEN '{from_date}' AND '{to_date}'
        """
        
        # تنفيذ الاستعلامين
        cursor.execute(incoming_query)
        incoming_docs = cursor.fetchall()
        cursor.execute(outgoing_query)
        outgoing_docs = cursor.fetchall()
        conn.close()
        
        # دمج وترتيب البيانات حسب التاريخ
        all_docs = sorted(incoming_docs + outgoing_docs, key=lambda x: (x[3], x[1]))
        
        # إضافة العناوين والمستندات إلى الشجرة
        current_date = None
        date_group_id = None
        
        for doc in all_docs:
            doc_date = doc[3]
            if doc_date != current_date:
                current_date = doc_date
                # إضافة عنوان التاريخ
                date_group_id = self.tree.insert(
                    "", tk.END, 
                    values=('', '', '', '', f"📅 تاريخ: {current_date}", '', '', ''), 
                    tags=('group',)
                )
            
            # إضافة المستند
            self.tree.insert(date_group_id, tk.END, values=doc)
            
        # توسيع جميع العناصر (لضمان رؤية المجموعات)
        for item in self.tree.get_children():
            self.tree.item(item, open=True)
            
        messagebox.showinfo("نجاح", f"✅ تم تحميل {len(all_docs)} سجل.")
        
    def _fetch_employee_report(self, from_date, to_date):
        """جلب الوارد والصادر وتجميعهما وعرضهما حسب الموظف"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # 1. جلب بيانات الوارد (مع تجميعها حسب الموظف)
        incoming_query = f"""
            SELECT 
                emp.name AS employee_name,
                i.id, 
                'وارد' AS doc_type,
                i.register_number,
                i.date,
                i.title,
                s.source_name AS source_destination,
                spec.specialization_name
            FROM incoming_documents i
            LEFT JOIN employees emp ON i.employee_id = emp.id
            LEFT JOIN incoming_sources s ON i.source_id = s.id
            LEFT JOIN specializations spec ON i.specialization_id = spec.id
            WHERE i.date BETWEEN '{from_date}' AND '{to_date}'
        """
        
        # 2. جلب بيانات الصادر (مع تجميعها حسب الموظف)
        outgoing_query = f"""
            SELECT 
                emp.name AS employee_name,
                o.id, 
                'صادر' AS doc_type,
                o.register_number,
                o.date,
                o.title,
                d.destination_name AS source_destination,
                spec.specialization_name
            FROM outgoing_documents o
            LEFT JOIN employees emp ON o.employee_id = emp.id
            LEFT JOIN outgoing_destinations d ON o.destination_id = d.id
            LEFT JOIN specializations spec ON o.specialization_id = spec.id
            WHERE o.date BETWEEN '{from_date}' AND '{to_date}'
        """
        
        # تنفيذ الاستعلامين
        cursor.execute(incoming_query)
        incoming_docs = cursor.fetchall()
        cursor.execute(outgoing_query)
        outgoing_docs = cursor.fetchall()
        conn.close()

        # دمج البيانات
        all_docs = incoming_docs + outgoing_docs
        
        # تجميع البيانات حسب الموظف (العنصر الأول في كل صف)
        grouped_data = {}
        for doc in all_docs:
            employee_name = doc[0] or "غير محدد"
            if employee_name not in grouped_data:
                grouped_data[employee_name] = []
            grouped_data[employee_name].append(doc[1:]) # إضافة بقية البيانات فقط

        # إضافة البيانات المجمعة للشجرة
        total_count = 0
        for employee, docs in grouped_data.items():
            total_count += len(docs)
            # إضافة عنوان الموظف
            parent = self.tree.insert(
                "", tk.END, 
                values=(
                    '', '', '', '', 
                    f"🧑‍💼 الموظف: {employee}", 
                    f"عدد المكاتبات: {len(docs)}", 
                    '', 
                    employee
                ), 
                tags=('group',)
            )
            
            # إضافة المكاتبات تحت الموظف
            for doc in docs:
                # doc: (id, doc_type, register_number, date, title, source_destination, specialization_name)
                # ترتيب القيم ليتناسب مع أعمدة Treeview: 
                # (ID, doc_type, register_number, date, title, source_destination, specialization_name, employee_name)
                # doc[6] هو employee_name (الذي تم إزالته من doc)
                
                # إضافة الموظف يدوياً ليتوافق مع الأعمدة
                doc_to_insert = list(doc)
                doc_to_insert.append(employee) 
                
                self.tree.insert(parent, tk.END, values=doc_to_insert)
        
        # توسيع جميع العناصر
        for item in self.tree.get_children():
            self.tree.item(item, open=True)

        messagebox.showinfo("نجاح", f"✅ تم تحميل حركة {len(grouped_data)} موظف بإجمالي {total_count} سجل.")

    # -------------------
    # وظائف التصدير والطباعة
    # -------------------
        
    def export_report(self, export_format):
        """تصدير التقرير إلى صيغة محددة"""
        # يجب تثبيت المكتبات الخارجية (مثل openpyxl أو reportlab) لتفعيل هذه الميزة
        file_path = f"reports/تقرير_{self.get_report_title()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{export_format}"
        
        if not os.path.exists("reports"):
            os.makedirs("reports")
            
        messagebox.showinfo(
            "تصدير", 
            f"سيتم تطوير ميزة التصدير لـ {export_format.upper()} في الإصدار القادم.\n\n"
            f"مسار التصدير الافتراضي: {file_path}"
        )

    def print_report(self):
        """طباعة التقرير"""
        messagebox.showinfo("طباعة", "سيتم تطوير ميزة الطباعة في الإصدار القادم.")