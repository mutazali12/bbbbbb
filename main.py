import tkinter as tk
from gui_main import MainWindow
from config import Config

def main():
    try:
        root = tk.Tk()
        app = MainWindow(root)
        root.mainloop()
    except Exception as e:
        print(f"حدث خطأ: {e}")
        input("اضغط Enter للإغلاق...")

if __name__ == "__main__":
    main()
