# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import database
from config import Config

class EmployeesWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("إدارة الموظفين")
        self.window.geometry("1000x600")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.db = database.Database()
        self.selected_id = None
        
        self.create_widgets()
        self.load_employees()
        self.clear_form() # لتعيين تاريخ البدء الحالي
        
    def create_widgets(self):
        # الإطار الرئيسي للعرض
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # -------------------
        # عنوان الشاشة
        # -------------------
        title_label = ttk.Label(
            main_frame, 
            text="إدارة وتسجيل الموظفين", 
            font=(Config.FONT_FAMILY, 18, "bold"),
            foreground=Config.COLOR_PRIMARY
        )
        title_label.pack(pady=10, anchor='e')
        
        # -------------------
        # إطار الإدخال والتحكم
        # -------------------
        input_frame = ttk.LabelFrame(main_frame, text="بيانات الموظف", padding="10")
        input_frame.pack(pady=10, padx=5, fill=tk.X)
        
        # إعداد تخطيط شبكي (Grid) يدعم اتجاه RTL
        input_frame.columnconfigure(0, weight=1)
        input_frame.columnconfigure(2, weight=1)
        
        # -------------------
        # الصف الأول: الاسم والوظيفة
        # -------------------
        
        # حقل الاسم
        ttk.Label(input_frame, text="الاسم:").grid(row=0, column=3, padx=5, pady=5, sticky="e")
        self.name_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.name_entry.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        # حقل الوظيفة
        ttk.Label(input_frame, text="المسمى الوظيفي:").grid(row=0, column=1, padx=5, pady=5, sticky="e")
        self.job_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.job_entry.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        # -------------------
        # الصف الثاني: تاريخ البدء وتاريخ الانتهاء
        # -------------------
        
        # حقل تاريخ البدء
        ttk.Label(input_frame, text="تاريخ البدء:").grid(row=1, column=3, padx=5, pady=5, sticky="e")
        self.start_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.start_entry.grid(row=1, column=2, padx=5, pady=5, sticky="ew")
        
        # حقل تاريخ الانتهاء (اختياري)
        ttk.Label(input_frame, text="تاريخ الانتهاء:").grid(row=1, column=1, padx=5, pady=5, sticky="e")
        self.end_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.end_entry.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        # -------------------
        # أزرار التحكم
        # -------------------
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="💾 حفظ موظف", command=self.save_employee).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="✍️ تعديل موظف", command=self.update_employee).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="🗑 حذف موظف", command=self.delete_employee).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="➕ جديد", command=self.clear_form).pack(side=tk.RIGHT, padx=5)

        # -------------------
        # جدول عرض البيانات
        # -------------------
        
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        
        columns = ("id", "name", "job_title", "start_date", "end_date")
        self.tree = ttk.Treeview(
            tree_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.tree.yview)
        
        # تحديد أسماء الأعمدة واتجاه النص (RTL)
        self.tree.heading("name", text="الاسم")
        self.tree.heading("job_title", text="المسمى الوظيفي")
        self.tree.heading("start_date", text="تاريخ البدء")
        self.tree.heading("end_date", text="تاريخ الانتهاء")
        self.tree.heading("id", text="ID")
        
        # تعديل عرض الأعمدة
        self.tree.column("id", width=0, stretch=tk.NO) # إخفاء الـ ID
        self.tree.column("name", width=250, anchor='e')
        self.tree.column("job_title", width=250, anchor='e')
        self.tree.column("start_date", width=150, anchor='center')
        self.tree.column("end_date", width=150, anchor='center')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    # -------------------
    # وظائف التحكم (CRUD)
    # -------------------
        
    def save_employee(self):
        """حفظ موظف جديد"""
        name = self.name_entry.get().strip()
        job_title = self.job_entry.get().strip()
        start_date = self.start_entry.get().strip()
        end_date = self.end_entry.get().strip()

        if not name or not job_title or not start_date:
            messagebox.showwarning("تحذير", "يرجى ملء حقول الاسم، المسمى الوظيفي، وتاريخ البدء.")
            return

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO employees (name, job_title, start_date, end_date) VALUES (?, ?, ?, ?)",
                (name, job_title, start_date, end_date)
            )
            conn.commit()
            messagebox.showinfo("نجاح", "✅ تم حفظ الموظف بنجاح")
            self.clear_form()
            self.load_employees()

        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء الحفظ: {e}")
        finally:
            if conn:
                conn.close()

    def update_employee(self):
        """تعديل بيانات موظف موجود"""
        if not self.selected_id:
            messagebox.showwarning("تحذير", "يرجى تحديد موظف للتعديل أولاً.")
            return

        name = self.name_entry.get().strip()
        job_title = self.job_entry.get().strip()
        start_date = self.start_entry.get().strip()
        end_date = self.end_entry.get().strip()
        
        if not name or not job_title or not start_date:
            messagebox.showwarning("تحذير", "يرجى ملء حقول الاسم، المسمى الوظيفي، وتاريخ البدء.")
            return

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE employees SET name=?, job_title=?, start_date=?, end_date=? WHERE id=?",
                (name, job_title, start_date, end_date, self.selected_id)
            )
            conn.commit()
            messagebox.showinfo("نجاح", "✅ تم تعديل بيانات الموظف بنجاح")
            self.clear_form()
            self.load_employees()

        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء التعديل: {e}")
        finally:
            if conn:
                conn.close()

    def delete_employee(self):
        """حذف موظف"""
        if not self.selected_id:
            messagebox.showwarning("تحذير", "يرجى تحديد موظف للحذف أولاً.")
            return

        if messagebox.askyesno("تأكيد الحذف", "هل أنت متأكد من رغبتك في حذف هذا الموظف؟"):
            try:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM employees WHERE id=?", (self.selected_id,))
                conn.commit()
                messagebox.showinfo("نجاح", "✅ تم حذف الموظف بنجاح")
                self.clear_form()
                self.load_employees()

            except Exception as e:
                messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء الحذف: {e}")
            finally:
                if conn:
                    conn.close()

    # -------------------
    # وظائف عرض البيانات
    # -------------------

    def load_employees(self):
        """جلب جميع سجلات الموظفين وعرضها في الجدول"""
        # مسح البيانات القديمة
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, job_title, start_date, end_date FROM employees ORDER BY id DESC")
            employees = cursor.fetchall()
            
            # إضافة السجلات إلى الجدول
            for emp in employees:
                # التأكد من أن حقل تاريخ الانتهاء لا يعرض None
                emp_list = list(emp)
                if emp_list[4] is None:
                    emp_list[4] = ''
                
                self.tree.insert("", tk.END, values=emp_list)
                
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تحميل سجلات الموظفين: {e}")
        finally:
            if conn:
                conn.close()

    def on_select(self, event):
        """عند اختيار سجل من الجدول، قم بملء حقول الإدخال"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            # قيم الأعمدة: (id, name, job_title, start_date, end_date)
            
            self.selected_id = values[0]
            self.clear_form(set_date=False) 
            
            # ملء حقول الإدخال
            self.name_entry.insert(0, values[1])
            self.job_entry.insert(0, values[2])
            self.start_entry.insert(0, values[3])
            self.end_entry.insert(0, values[4])

        else:
            self.clear_form()

    def clear_form(self, set_date=True):
        """مسح حقول الإدخال والتهيئات"""
        self.name_entry.delete(0, tk.END)
        self.job_entry.delete(0, tk.END)
        self.start_entry.delete(0, tk.END)
        self.end_entry.delete(0, tk.END)
        
        self.selected_id = None
        self.name_entry.focus_set()
        
        if set_date:
            # تعيين تاريخ اليوم لتاريخ البدء بشكل افتراضي
            self.start_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))