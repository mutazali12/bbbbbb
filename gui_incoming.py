# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os
import shutil
import webbrowser
import sqlite3

from config import Config
from database import Database

class IncomingWindow:
    def __init__(self, parent, search_mode=False):
        self.parent = parent
        self.search_mode = search_mode
        self.window = tk.Toplevel(parent)
        
        # تعيين العنوان والحجم
        self.window.title("بحث في الوارد" if search_mode else "تسجيل الوارد")
        self.window.geometry("1300x750")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.db = Database()
        self.selected_id = None
        self.current_file_path = "" # مسار الملف المرفق الحالي
        
        self.create_widgets()
        
        if self.search_mode:
            self.load_incoming_documents()
        else:
            self.clear_form()
            # عند وضع التركيز على أول حقل، يبدأ المستخدم في الكتابة مباشرة
            self.register_number_entry.focus_set() 
    
    # ==========================================================
    # 1. إنشاء العناصر (Widgets)
    # ==========================================================
    
    def create_widgets(self):
        # الإطار الرئيسي للعرض
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # -------------------
        # عنوان الشاشة
        # -------------------
        title_text = "بحث في سجلات الوارد" if self.search_mode else "تسجيل الوارد"
        title_label = ttk.Label(
            main_frame, 
            text=title_text, 
            font=(Config.FONT_FAMILY, 18, "bold"),
            foreground=Config.COLOR_PRIMARY
        )
        title_label.pack(pady=10, anchor='e')
        
        # -------------------
        # إطار الإدخال والتحكم
        # -------------------
        input_frame = ttk.LabelFrame(main_frame, text="بيانات الوارد", padding="10")
        input_frame.pack(pady=10, padx=5, fill=tk.X)
        
        # إعداد تخطيط شبكي (Grid) يدعم اتجاه RTL
        input_frame.columnconfigure(0, weight=1)
        input_frame.columnconfigure(2, weight=1)
        input_frame.columnconfigure(4, weight=1)
        
        row_widgets = []
        
        # وظيفة مساعدة لإنشاء حقل بخصائص RTL
        def create_entry_field(parent, label_text, row, col_start, var=None):
            # Label
            ttk.Label(parent, text=f"{label_text}:").grid(row=row, column=col_start + 1, padx=5, pady=5, sticky="e")
            # Entry/Combobox
            if label_text in ["النوع", "الاختصاص", "الموظف", "الجهة"]:
                widget = ttk.Combobox(parent, textvariable=var, width=35, state='readonly', justify='right')
            else:
                widget = ttk.Entry(parent, textvariable=var, width=35, justify='right')
                # ربط حدث الضغط على زر Enter لتسهيل الإدخال السريع
                widget.bind('<Return>', self.save_or_update_incoming) 
            
            widget.grid(row=row, column=col_start, padx=5, pady=5, sticky="ew")
            return widget

        # الصف الأول
        self.register_number_entry = create_entry_field(input_frame, "رقم التسجيل", 0, 4)
        self.incoming_number_entry = create_entry_field(input_frame, "رقم الوارد", 0, 2)
        self.serial_entry = create_entry_field(input_frame, "الرقم المسلسل", 0, 0)

        # الصف الثاني
        self.date_entry = create_entry_field(input_frame, "التاريخ", 1, 4)
        # Type
        type_var = tk.StringVar()
        self.type_combo = create_entry_field(input_frame, "النوع", 1, 2, var=type_var)
        self.type_combo['values'] = self.db.get_dropdown_data('incoming_types', 'type_name')
        
        # Source
        source_var = tk.StringVar()
        self.source_combo = create_entry_field(input_frame, "الجهة", 1, 0, var=source_var)
        self.source_combo['values'] = self.db.get_dropdown_data('incoming_sources', 'source_name')

        # الصف الثالث
        # Specialization
        spec_var = tk.StringVar()
        self.specialization_combo = create_entry_field(input_frame, "الاختصاص", 2, 4, var=spec_var)
        self.specialization_combo['values'] = self.db.get_dropdown_data('specializations', 'specialization_name')

        # Employee
        employee_var = tk.StringVar()
        self.employee_combo = create_entry_field(input_frame, "الموظف", 2, 2, var=employee_var)
        self.employee_combo['values'] = self.db.get_dropdown_data('employees', 'name')
        
        # حقل العنوان (ياخذ عرض أكبر)
        ttk.Label(input_frame, text="العنوان/الموضوع:").grid(row=2, column=1, padx=5, pady=5, sticky="e")
        self.title_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.title_entry.grid(row=2, column=0, padx=5, pady=5, sticky="ew")
        
        # -------------------
        # إدارة المرفقات
        # -------------------
        attachment_frame = ttk.LabelFrame(input_frame, text="إدارة المرفق", padding="5")
        attachment_frame.grid(row=3, column=0, columnspan=5, pady=10, padx=5, sticky="ew")
        
        # حقل عرض مسار الملف
        self.file_path_var = tk.StringVar(value="لا يوجد مرفق محدد")
        ttk.Label(attachment_frame, textvariable=self.file_path_var, width=70, anchor='e').pack(side=tk.RIGHT, padx=5, fill=tk.X, expand=True)

        # زر فتح المرفق (معطل مبدئياً)
        self.open_attachment_btn = ttk.Button(
            attachment_frame,
            text="📂 فتح المرفق",
            command=self.open_attachment,
            state=tk.DISABLED
        )
        self.open_attachment_btn.pack(side=tk.LEFT, padx=5)
        
        # زر اختيار المرفق
        ttk.Button(
            attachment_frame,
            text="📎 اختيار مرفق",
            command=self.select_attachment
        ).pack(side=tk.LEFT, padx=5)

        # -------------------
        # أزرار التحكم
        # -------------------
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        self.save_button = ttk.Button(button_frame, text="💾 حفظ السجل", command=self.save_or_update_incoming)
        self.save_button.pack(side=tk.RIGHT, padx=5)
        
        self.update_button = ttk.Button(button_frame, text="✍️ تعديل السجل", command=self.update_incoming, state=tk.DISABLED)
        self.update_button.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(button_frame, text="🗑 حذف السجل", command=self.delete_incoming, style='TButton', state=tk.DISABLED).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="➕ سجل جديد", command=self.clear_form, style='TButton').pack(side=tk.RIGHT, padx=5)
        
        # -------------------
        # جدول عرض البيانات
        # -------------------
        
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        
        columns = ("id", "reg_num", "inc_num", "serial_num", "date", "type", "title", "spec", "emp", "source")
        self.tree = ttk.Treeview(
            tree_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.tree.yview)
        
        # تحديد أسماء الأعمدة واتجاه النص (RTL)
        self.tree.heading("reg_num", text="رقم التسجيل")
        self.tree.heading("inc_num", text="رقم الوارد")
        self.tree.heading("serial_num", text="مسلسل")
        self.tree.heading("date", text="التاريخ")
        self.tree.heading("type", text="النوع")
        self.tree.heading("title", text="العنوان")
        self.tree.heading("spec", text="الاختصاص")
        self.tree.heading("emp", text="الموظف")
        self.tree.heading("source", text="الجهة")
        self.tree.heading("id", text="ID")
        
        # تعديل عرض الأعمدة
        self.tree.column("id", width=0, stretch=tk.NO) # إخفاء الـ ID
        self.tree.column("reg_num", width=100, anchor='center')
        self.tree.column("inc_num", width=100, anchor='center')
        self.tree.column("serial_num", width=80, anchor='center')
        self.tree.column("date", width=100, anchor='center')
        self.tree.column("type", width=100, anchor='e')
        self.tree.column("title", width=300, anchor='e')
        self.tree.column("spec", width=100, anchor='e')
        self.tree.column("emp", width=120, anchor='e')
        self.tree.column("source", width=120, anchor='e')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
        # إذا كان وضع بحث، قم بإخفاء أزرار الحفظ واستبدالها بزر بحث
        if self.search_mode:
            self.save_button.config(text="🔎 بحث", command=self.search_incoming_documents)
            self.update_button.config(state=tk.DISABLED, text="عرض السجل")
            self.update_button.config(command=self.show_record)
            # إخفاء باقي أزرار التحكم
            for widget in button_frame.winfo_children():
                if widget not in [self.save_button, self.update_button, button_frame.winfo_children()[-1]]: # الاحتفاظ بزر البحث والتعديل و جديد
                    widget.pack_forget()


    # ==========================================================
    # 2. وظائف إدارة المرفقات (Attachment)
    # ==========================================================
    
    def select_attachment(self):
        """فتح نافذة لاختيار الملف"""
        file_path = filedialog.askopenfilename(
            title="اختر ملف المرفق",
            filetypes=[("ملفات الوثائق", "*.pdf *.docx *.xlsx *.jpg *.png"), ("جميع الملفات", "*.*")]
        )
        if file_path:
            # عرض المسار المؤقت في الواجهة
            self.file_path_var.set(os.path.basename(file_path))
            self.current_file_path = file_path # حفظ المسار الأصلي مؤقتاً
            self.open_attachment_btn.config(state=tk.NORMAL, text="📂 فتح المرفق")
        else:
            self.file_path_var.set("لا يوجد مرفق محدد")
            self.current_file_path = ""
            self.open_attachment_btn.config(state=tk.DISABLED)

    def open_attachment(self):
        """فتح المرفق باستخدام متصفح النظام"""
        if self.selected_id:
            # إذا كان هناك سجل مُحدد، قم بتحميل المسار النسبي من قاعدة البيانات
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT file_path FROM incoming_documents WHERE id = ?", (self.selected_id,))
            relative_path = cursor.fetchone()[0]
            conn.close()
            
            if relative_path:
                full_path = os.path.join(Config.DOCUMENTS_DIR, relative_path)
                try:
                    webbrowser.open(full_path)
                except Exception as e:
                    messagebox.showerror("خطأ", f"فشل فتح المرفق: {e}")
            else:
                 messagebox.showwarning("تنبيه", "هذا السجل لا يحتوي على مرفق.")
        
        elif self.current_file_path:
            # إذا كان هناك ملف مختار حديثاً (قبل الحفظ)
            try:
                webbrowser.open(self.current_file_path)
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل فتح الملف المؤقت: {e}")
        else:
            messagebox.showwarning("تنبيه", "لا يوجد مرفق للاطلاع عليه.")
            
    # ==========================================================
    # 3. وظائف الإدخال والتحكم (CRUD)
    # ==========================================================

    def _process_attachment_file(self):
        """نسخ الملف المختار إلى مجلد المرفقات وحفظ المسار النسبي."""
        if not self.current_file_path or not os.path.exists(self.current_file_path):
            return "" # لا يوجد ملف ليتم حفظه

        try:
            # الحصول على اسم الملف وتوليد اسم فريد (للتأكد من عدم التضارب)
            original_filename = os.path.basename(self.current_file_path)
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            # دمج رقم التسجيل في اسم الملف لسهولة التعرف عليه
            reg_num = self.register_number_entry.get().strip()
            new_filename = f"{reg_num}_{timestamp}_{original_filename}"
            
            destination_path = os.path.join(Config.DOCUMENTS_DIR, new_filename)
            
            # نسخ الملف
            shutil.copy2(self.current_file_path, destination_path)
            
            # إرجاع المسار النسبي الذي سيتم حفظه في قاعدة البيانات
            return new_filename
        except Exception as e:
            messagebox.showerror("خطأ في المرفق", f"فشل نسخ الملف: {e}")
            return ""

    def save_or_update_incoming(self, event=None):
        """حفظ أو تحديث السجل بناءً على ما إذا كان هناك ID محدد"""
        if self.selected_id:
            self.update_incoming()
        else:
            self.save_incoming()

    def save_incoming(self):
        """حفظ سجل وارد جديد"""
        reg_num = self.register_number_entry.get().strip()
        date = self.date_entry.get().strip()
        title = self.title_entry.get().strip()
        
        if not reg_num or not date or not title:
            messagebox.showwarning("تحذير", "يرجى ملء حقول رقم التسجيل، التاريخ، والعنوان.")
            return

        # معالجة المرفق أولاً
        file_path_to_save = self._process_attachment_file()
        
        # الحصول على IDs من الأسماء المختارة
        type_id = self.db.get_id_by_name('incoming_types', 'type_name', self.type_combo.get())
        spec_id = self.db.get_id_by_name('specializations', 'specialization_name', self.specialization_combo.get())
        emp_id = self.db.get_id_by_name('employees', 'name', self.employee_combo.get())
        source_id = self.db.get_id_by_name('incoming_sources', 'source_name', self.source_combo.get())

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO incoming_documents (
                    register_number, incoming_number, serial_number, date, 
                    type_id, title, specialization_id, employee_id, source_id, file_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    reg_num,
                    self.incoming_number_entry.get().strip(),
                    self.serial_entry.get().strip(),
                    date,
                    type_id,
                    title,
                    spec_id,
                    emp_id,
                    source_id,
                    file_path_to_save # المسار النسبي للمرفق
                )
            )
            conn.commit()
            messagebox.showinfo("نجاح", "✅ تم حفظ سجل الوارد بنجاح")
            self.clear_form()
            self.load_incoming_documents()

        except sqlite3.IntegrityError:
            messagebox.showerror("خطأ", "❌ رقم التسجيل مكرر بالفعل. يرجى إدخال رقم فريد.")
        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء الحفظ: {e}")
        finally:
            if conn:
                conn.close()

    def update_incoming(self):
        """تعديل سجل وارد موجود"""
        if not self.selected_id:
            messagebox.showwarning("تحذير", "يرجى تحديد سجل للتعديل أولاً.")
            return

        reg_num = self.register_number_entry.get().strip()
        date = self.date_entry.get().strip()
        title = self.title_entry.get().strip()
        
        if not reg_num or not date or not title:
            messagebox.showwarning("تحذير", "يرجى ملء حقول رقم التسجيل، التاريخ، والعنوان.")
            return

        # عند التعديل، لا تقم بمعالجة المرفق إلا إذا تم اختيار مرفق جديد.
        # إذا تم اختيار ملف جديد، سنقوم بحفظه، وإلا سنحتفظ بالمسار القديم.
        if self.current_file_path:
             # يتم حفظ الملف الجديد
            file_path_to_update = self._process_attachment_file()
            # مسح المسار القديم في مجلد الوثائق إذا وجد (اختياري لتحسين المساحة)
            # يمكنك إضافة كود هنا لحذف الملف القديم المرتبط بالـ ID
        else:
             # لا يوجد ملف جديد تم اختياره، احتفظ بالمسار الموجود في قاعدة البيانات
            file_path_to_update = None 

        # الحصول على IDs من الأسماء المختارة
        type_id = self.db.get_id_by_name('incoming_types', 'type_name', self.type_combo.get())
        spec_id = self.db.get_id_by_name('specializations', 'specialization_name', self.specialization_combo.get())
        emp_id = self.db.get_id_by_name('employees', 'name', self.employee_combo.get())
        source_id = self.db.get_id_by_name('incoming_sources', 'source_name', self.source_combo.get())

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # بناء استعلام التعديل ديناميكياً لتحديث حقل file_path فقط إذا تم اختيار ملف جديد
            query = """UPDATE incoming_documents SET 
                register_number=?, incoming_number=?, serial_number=?, date=?, 
                type_id=?, title=?, specialization_id=?, employee_id=?, source_id=?
            """
            params = [
                reg_num, self.incoming_number_entry.get().strip(), self.serial_entry.get().strip(), date, 
                type_id, title, spec_id, emp_id, source_id
            ]

            if file_path_to_update is not None:
                query += ", file_path=?"
                params.append(file_path_to_update)
            
            query += " WHERE id=?"
            params.append(self.selected_id)
            
            cursor.execute(query, tuple(params))
            conn.commit()
            messagebox.showinfo("نجاح", "✅ تم تعديل سجل الوارد بنجاح")
            self.clear_form()
            self.load_incoming_documents()

        except sqlite3.IntegrityError:
            messagebox.showerror("خطأ", "❌ رقم التسجيل مكرر بالفعل. يرجى إدخال رقم فريد.")
        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء التعديل: {e}")
        finally:
            if conn:
                conn.close()

    def delete_incoming(self):
        """حذف سجل وارد"""
        if not self.selected_id:
            messagebox.showwarning("تحذير", "يرجى تحديد سجل للحذف أولاً.")
            return

        if messagebox.askyesno("تأكيد الحذف", "هل أنت متأكد من رغبتك في حذف هذا السجل؟"):
            try:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                
                # يمكنك إضافة كود هنا لحذف الملف المرفق من مجلد documents/ إذا أردت

                cursor.execute("DELETE FROM incoming_documents WHERE id=?", (self.selected_id,))
                conn.commit()
                messagebox.showinfo("نجاح", "✅ تم حذف سجل الوارد بنجاح")
                self.clear_form()
                self.load_incoming_documents()

            except Exception as e:
                messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء الحذف: {e}")
            finally:
                if conn:
                    conn.close()

    # ==========================================================
    # 4. وظائف جلب وعرض البيانات
    # ==========================================================
    
    def on_select(self, event):
        """عند اختيار سجل من الجدول، قم بملء حقول الإدخال"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            # قيم الأعمدة: (id, reg_num, inc_num, serial_num, date, type, title, spec, emp, source)
            
            self.selected_id = values[0]
            self.clear_form(clear_attachment=False) # لا يمسح المسار الحالي للملف مؤقتاً
            
            # ملء حقول الإدخال
            self.register_number_entry.insert(0, values[1])
            self.incoming_number_entry.insert(0, values[2])
            self.serial_entry.insert(0, values[3])
            self.date_entry.insert(0, values[4])
            self.type_combo.set(values[5])
            self.title_entry.insert(0, values[6])
            self.specialization_combo.set(values[7])
            self.employee_combo.set(values[8])
            self.source_combo.set(values[9])
            
            # تفعيل أزرار التحكم
            self.save_button.config(state=tk.DISABLED)
            self.update_button.config(state=tk.NORMAL, text="✍️ تعديل السجل")
            self.window.winfo_children()[-1].winfo_children()[-3].config(state=tk.NORMAL) # زر الحذف
            
            # جلب مسار المرفق وعرضه
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT file_path FROM incoming_documents WHERE id = ?", (self.selected_id,))
            file_path = cursor.fetchone()[0]
            conn.close()
            
            if file_path:
                self.file_path_var.set(f"✅ مرفق موجود: {os.path.basename(file_path)}")
                self.open_attachment_btn.config(state=tk.NORMAL, text="📂 فتح المرفق")
            else:
                self.file_path_var.set("لا يوجد مرفق لهذا السجل.")
                self.open_attachment_btn.config(state=tk.DISABLED)
                
            self.current_file_path = "" # تصفير المسار المؤقت، يجب على المستخدم اختيار ملف جديد للتعديل
            
        else:
            self.clear_form()

    def load_incoming_documents(self):
        """جلب جميع سجلات الوارد مع أسماء الجهات والموظفين وعرضها في الجدول"""
        # مسح البيانات القديمة
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # استعلام متقدم لجلب الأسماء بدلاً من الـ IDs
            query = """
            SELECT 
                d.id, d.register_number, d.incoming_number, d.serial_number, d.date, 
                t.type_name, d.title, s.specialization_name, e.name, src.source_name, d.file_path
            FROM incoming_documents d
            LEFT JOIN incoming_types t ON d.type_id = t.id
            LEFT JOIN specializations s ON d.specialization_id = s.id
            LEFT JOIN employees e ON d.employee_id = e.id
            LEFT JOIN incoming_sources src ON d.source_id = src.id
            ORDER BY d.id DESC 
            LIMIT 100 -- جلب آخر 100 سجل فقط لتحسين الأداء
            """
            cursor.execute(query)
            documents = cursor.fetchall()
            
            # إضافة السجلات إلى الجدول
            for doc in documents:
                # نحذف مسار الملف (doc[10]) قبل إضافته للـ Treeview، لأننا لا نحتاجه في العرض
                self.tree.insert("", tk.END, values=doc[:-1])
                
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تحميل سجلات الوارد: {e}")
        finally:
            if conn:
                conn.close()

    def search_incoming_documents(self):
        """البحث المتقدم في سجلات الوارد بناءً على الحقول المملوءة"""
        # مسح البيانات القديمة
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        search_params = {
            'reg_num': self.register_number_entry.get().strip(),
            'inc_num': self.incoming_number_entry.get().strip(),
            'serial_num': self.serial_entry.get().strip(),
            'date': self.date_entry.get().strip(),
            'type_name': self.type_combo.get().strip(),
            'title': self.title_entry.get().strip(),
            'spec_name': self.specialization_combo.get().strip(),
            'emp_name': self.employee_combo.get().strip(),
            'source_name': self.source_combo.get().strip()
        }
        
        # بناء استعلام البحث الديناميكي
        base_query = """
            SELECT 
                d.id, d.register_number, d.incoming_number, d.serial_number, d.date, 
                t.type_name, d.title, s.specialization_name, e.name, src.source_name, d.file_path
            FROM incoming_documents d
            LEFT JOIN incoming_types t ON d.type_id = t.id
            LEFT JOIN specializations s ON d.specialization_id = s.id
            LEFT JOIN employees e ON d.employee_id = e.id
            LEFT JOIN incoming_sources src ON d.source_id = src.id
        """
        
        where_clauses = []
        query_values = []
        
        # إضافة شروط البحث بناءً على الحقول المملوءة
        if search_params['reg_num']:
            where_clauses.append("d.register_number LIKE ?")
            query_values.append(f"%{search_params['reg_num']}%")
        if search_params['inc_num']:
            where_clauses.append("d.incoming_number LIKE ?")
            query_values.append(f"%{search_params['inc_num']}%")
        if search_params['serial_num']:
            where_clauses.append("d.serial_number LIKE ?")
            query_values.append(f"%{search_params['serial_num']}%")
        if search_params['date']:
            where_clauses.append("d.date LIKE ?")
            query_values.append(f"%{search_params['date']}%") # يمكن تحسين هذا إلى = إذا تم إدخال تاريخ كامل
        if search_params['title']:
            where_clauses.append("d.title LIKE ?")
            query_values.append(f"%{search_params['title']}%")
        if search_params['type_name']:
            where_clauses.append("t.type_name = ?")
            query_values.append(search_params['type_name'])
        if search_params['spec_name']:
            where_clauses.append("s.specialization_name = ?")
            query_values.append(search_params['spec_name'])
        if search_params['emp_name']:
            where_clauses.append("e.name = ?")
            query_values.append(search_params['emp_name'])
        if search_params['source_name']:
            where_clauses.append("src.source_name = ?")
            query_values.append(search_params['source_name'])

        # تجميع الاستعلام النهائي
        full_query = base_query
        if where_clauses:
            full_query += " WHERE " + " AND ".join(where_clauses)
            
        full_query += " ORDER BY d.date DESC"

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(full_query, tuple(query_values))
            documents = cursor.fetchall()
            conn.close()
            
            if not documents:
                messagebox.showinfo("بحث", "لا توجد نتائج مطابقة لمعايير البحث.")
                return

            # إضافة نتائج البحث إلى الجدول
            for doc in documents:
                self.tree.insert("", tk.END, values=doc[:-1])
                
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تنفيذ عملية البحث: {e}")

    def clear_form(self, clear_attachment=True):
        """مسح حقول الإدخال والتهيئات"""
        self.register_number_entry.delete(0, tk.END)
        self.incoming_number_entry.delete(0, tk.END)
        self.serial_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.type_combo.set('')
        self.title_entry.delete(0, tk.END)
        self.specialization_combo.set('')
        self.employee_combo.set('')
        self.source_combo.set('')
        
        self.selected_id = None
        self.register_number_entry.focus_set()

        # إعادة تفعيل الأزرار لوضع "الحفظ"
        if not self.search_mode:
            self.save_button.config(state=tk.NORMAL)
            self.update_button.config(state=tk.DISABLED)
            self.window.winfo_children()[-1].winfo_children()[-3].config(state=tk.DISABLED) # زر الحذف

        if clear_attachment:
            self.current_file_path = ""
            self.file_path_var.set("لا يوجد مرفق محدد")
            self.open_attachment_btn.config(state=tk.DISABLED)

    def show_record(self):
        """فتح السجل المختار من نتائج البحث للتعديل"""
        selected = self.tree.selection()
        if selected:
            # إعادة فتح النافذة في وضع التسجيل (إذا أردت، أو ببساطة تغيير وضع الأزرار)
            # بما أننا ملأنا الحقول بـ on_select، يمكن ببساطة تمكين التعديل

            # تفعيل أزرار التحكم
            self.save_button.config(state=tk.DISABLED, text="💾 حفظ السجل")
            self.update_button.config(state=tk.NORMAL, text="✍️ تعديل السجل", command=self.update_incoming)
            self.window.winfo_children()[-1].winfo_children()[-3].config(state=tk.NORMAL) # زر الحذف
            
            messagebox.showinfo("تمكين التعديل", "تم تمكين حقول الإدخال للتعديل على السجل المختار.")
        else:
            messagebox.showwarning("تنبيه", "يرجى اختيار سجل من الجدول أولاً.")