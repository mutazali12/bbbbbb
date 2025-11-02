# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
import database
from config import Config

class TypesWindow:
    def __init__(self, parent, doc_type):
        self.parent = parent
        self.doc_type = doc_type  # 'incoming' or 'outgoing'
        self.window = tk.Toplevel(parent)
        
        # تحديد أسماء العناوين والجداول
        if doc_type == "incoming":
            self.window.title("إدارة أنواع الوارد")
            self.table_name = "incoming_types"
            self.title_text = "إدارة أنواع الوارد"
        else:
            self.window.title("إدارة أنواع الصادر")
            self.table_name = "outgoing_types"
            self.title_text = "إدارة أنواع الصادر"
            
        self.window.geometry("800x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.db = database.Database()
        self.selected_id = None
        self.create_widgets()
        self.load_types()
        self.clear_form() # تركيز على حقل الإدخال
    
    def create_widgets(self):
        # الإطار الرئيسي للعرض
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # -------------------
        # عنوان الشاشة
        # -------------------
        title_label = ttk.Label(
            main_frame, 
            text=self.title_text, 
            font=(Config.FONT_FAMILY, 18, "bold"),
            foreground=Config.COLOR_PRIMARY
        )
        title_label.pack(pady=10, anchor='e')
        
        # -------------------
        # إطار الإدخال والتحكم
        # -------------------
        input_frame = ttk.LabelFrame(main_frame, text="بيانات النوع", padding="10")
        input_frame.pack(pady=10, padx=5, fill=tk.X)
        
        # إعداد تخطيط شبكي (Grid) يدعم اتجاه RTL
        input_frame.columnconfigure(0, weight=1)
        
        # حقل اسم النوع
        ttk.Label(input_frame, text="اسم النوع:").grid(row=0, column=3, padx=5, pady=5, sticky="e")
        self.name_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.name_entry.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        # حقل الوصف
        ttk.Label(input_frame, text="الوصف:").grid(row=1, column=3, padx=5, pady=5, sticky="e")
        self.desc_entry = ttk.Entry(input_frame, width=35, justify='right')
        self.desc_entry.grid(row=1, column=2, padx=5, pady=5, sticky="ew")
        
        # -------------------
        # أزرار التحكم
        # -------------------
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="💾 حفظ النوع", command=self.save_type).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="✍️ تعديل النوع", command=self.update_type).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="🗑 حذف النوع", command=self.delete_type).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="➕ جديد", command=self.clear_form).pack(side=tk.RIGHT, padx=5)

        # -------------------
        # جدول عرض البيانات
        # -------------------
        
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        
        columns = ("id", "name", "description")
        self.tree = ttk.Treeview(
            tree_frame, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.tree.yview)
        
        # تحديد أسماء الأعمدة واتجاه النص (RTL)
        self.tree.heading("name", text="اسم النوع")
        self.tree.heading("description", text="الوصف")
        self.tree.heading("id", text="ID")
        
        # تعديل عرض الأعمدة
        self.tree.column("id", width=0, stretch=tk.NO) # إخفاء الـ ID
        self.tree.column("name", width=200, anchor='e')
        self.tree.column("description", width=400, anchor='e')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    # -------------------
    # وظائف التحكم (CRUD)
    # -------------------
        
    def save_type(self):
        """حفظ نوع جديد"""
        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()

        if not name:
            messagebox.showwarning("تحذير", "يرجى ملء حقل اسم النوع.")
            return

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO {self.table_name} (type_name, description) VALUES (?, ?)",
                (name, description)
            )
            conn.commit()
            messagebox.showinfo("نجاح", "✅ تم حفظ النوع بنجاح")
            self.clear_form()
            self.load_types()

        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء الحفظ: {e}")
        finally:
            if conn:
                conn.close()

    def update_type(self):
        """تعديل نوع موجود"""
        if not self.selected_id:
            messagebox.showwarning("تحذير", "يرجى تحديد نوع للتعديل أولاً.")
            return

        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()
        
        if not name:
            messagebox.showwarning("تحذير", "يرجى ملء حقل اسم النوع.")
            return

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                f"UPDATE {self.table_name} SET type_name=?, description=? WHERE id=?",
                (name, description, self.selected_id)
            )
            conn.commit()
            messagebox.showinfo("نجاح", "✅ تم تعديل النوع بنجاح")
            self.clear_form()
            self.load_types()

        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء التعديل: {e}")
        finally:
            if conn:
                conn.close()

    def delete_type(self):
        """حذف نوع"""
        if not self.selected_id:
            messagebox.showwarning("تحذير", "يرجى تحديد نوع للحذف أولاً.")
            return

        if messagebox.askyesno("تأكيد الحذف", "هل أنت متأكد من رغبتك في حذف هذا النوع؟"):
            try:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute(f"DELETE FROM {self.table_name} WHERE id=?", (self.selected_id,))
                conn.commit()
                messagebox.showinfo("نجاح", "✅ تم حذف النوع بنجاح")
                self.clear_form()
                self.load_types()

            except Exception as e:
                messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء الحذف: {e}")
            finally:
                if conn:
                    conn.close()

    # -------------------
    # وظائف عرض البيانات
    # -------------------

    def load_types(self):
        """جلب جميع سجلات الأنواع وعرضها في الجدول"""
        # مسح البيانات القديمة
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            # يتم استخدام type_name لتوحيد اسم العمود
            cursor.execute(f"SELECT id, type_name, description FROM {self.table_name} ORDER BY id DESC")
            types = cursor.fetchall()
            
            # إضافة السجلات إلى الجدول
            for type_data in types:
                self.tree.insert("", tk.END, values=type_data)
                
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تحميل سجلات الأنواع: {e}")
        finally:
            if conn:
                conn.close()

    def on_select(self, event):
        """عند اختيار سجل من الجدول، قم بملء حقول الإدخال"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            # قيم الأعمدة: (id, name, description)
            
            self.selected_id = values[0]
            self.clear_form() 
            
            # ملء حقول الإدخال
            self.name_entry.insert(0, values[1])
            self.desc_entry.insert(0, values[2])

        else:
            self.clear_form()

    def clear_form(self):
        """مسح حقول الإدخال والتهيئات"""
        self.name_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        
        self.selected_id = None
        self.name_entry.focus_set()