import tkinter as tk
from tkinter import ttk
import webbrowser
import urllib.request
import socket
from config import Config

class AboutWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("حول البرنامج - الدعم الفني")
        self.window.geometry("500x400")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        # العنوان الرئيسي
        title_frame = tk.Frame(self.window, bg=Config.COLOR_PRIMARY, height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="حول البرنامج والدعم الفني",
            font=("Arial", 16, "bold"),
            fg="white",
            bg=Config.COLOR_PRIMARY
        )
        title_label.pack(expand=True)
        
        # محتوى النافذة
        content_frame = tk.Frame(self.window, bg=Config.COLOR_LIGHT)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # معلومات البرنامج
        info_text = f"""
{Config.APP_TITLE}

الإصدار: {Config.VERSION}
المطور: {Config.DEVELOPER}

هذا البرنامج صمم خصيصاً لإدارة سجلات الوارد والصادر
بكفاءة وسهولة تامة. يدعم النظام جميع عمليات التسجيل
والبحث وإصدار التقارير اليومية والأسبوعية والشهرية.

المميزات:
• تسجيل كامل للوارد والصادر
• نظام بحث متقدم
• تقارير مفصلة وقابلة للطباعة
• واجهة مستخدم سهلة ومبسطة
• دعم كامل للغة العربية
"""
        info_label = tk.Label(
            content_frame,
            text=info_text,
            font=("Arial", 12),
            bg=Config.COLOR_LIGHT,
            justify=tk.RIGHT
        )
        info_label.pack(pady=10)
        
        # زر زيارة الموقع (يظهر فقط إذا كان هناك اتصال بالإنترنت)
        self.website_button = None
        if self.check_internet():
            self.website_button = tk.Button(
                content_frame,
                text="🛠 زيارة موقع الدعم الفني",
                font=("Arial", 12, "bold"),
                bg=Config.COLOR_SUCCESS,
                fg="white",
                command=self.open_website,
                width=20,
                height=2
            )
            self.website_button.pack(pady=10)
        
        # أزرار التحكم
        button_frame = tk.Frame(content_frame, bg=Config.COLOR_LIGHT)
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="إغلاق",
            command=self.window.destroy,
            bg=Config.COLOR_DANGER,
            fg="white",
            font=("Arial", 12),
            width=15
        ).pack()
    
    def check_internet(self, host='http://google.com'):
        try:
            urllib.request.urlopen(host, timeout=5)
            return True
        except:
            return False
    
    def open_website(self):
        webbrowser.open(Config.WEBSITE)
