import sqlite3
import os
from config import Config

class Database:
    def __init__(self):
        self.db_name = Config.DB_NAME
        self.init_database()
    
    def get_connection(self):
        """إنشاء اتصال بقاعدة البيانات"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """تهيئة قاعدة البيانات وإنشاء الجداول إذا لم تكن موجودة"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 1. جدول الموظفين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                job_title TEXT DEFAULT '',
                start_date TEXT DEFAULT '',
                end_date TEXT DEFAULT NULL
            )
        ''')
        
        # 2. جدول أنواع الوارد
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS incoming_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            )
        ''')
        
        # 3. جدول أنواع الصادر
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS outgoing_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            )
        ''')
        
        # 4. جدول جهات الوارد
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS incoming_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            )
        ''')
        
        # 5. جدول جهات الصادر
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS outgoing_destinations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destination_name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            )
        ''')
        
        # 6. جدول الاختصاصات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS specializations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                specialization_name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            )
        ''')
        
        # 7. جدول الوارد (تم إضافة file_path)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS incoming_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                register_number TEXT NOT NULL UNIQUE,
                incoming_number TEXT DEFAULT '',
                serial_number TEXT DEFAULT '',
                date TEXT NOT NULL,
                type_id INTEGER,
                title TEXT NOT NULL,
                specialization_id INTEGER,
                employee_id INTEGER,
                source_id INTEGER,
                file_path TEXT DEFAULT '', -- المسار النسبي للمرفق
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (type_id) REFERENCES incoming_types (id),
                FOREIGN KEY (specialization_id) REFERENCES specializations (id),
                FOREIGN KEY (employee_id) REFERENCES employees (id),
                FOREIGN KEY (source_id) REFERENCES incoming_sources (id)
            )
        ''')
        
        # 8. جدول الصادر (تم إضافة file_path)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS outgoing_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                register_number TEXT NOT NULL UNIQUE,
                date TEXT NOT NULL,
                type_id INTEGER,
                title TEXT NOT NULL,
                specialization_id INTEGER,
                employee_id INTEGER,
                destination_id INTEGER,
                file_path TEXT DEFAULT '', -- المسار النسبي للمرفق
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (type_id) REFERENCES outgoing_types (id),
                FOREIGN KEY (specialization_id) REFERENCES specializations (id),
                FOREIGN KEY (employee_id) REFERENCES employees (id),
                FOREIGN KEY (destination_id) REFERENCES outgoing_destinations (id)
            )
        ''')

        self._insert_initial_data(cursor)
        conn.commit()
        conn.close()

    def _insert_initial_data(self, cursor):
        """إدخال بيانات نموذجية لملء الـ Comboboxes"""
        
        # أنواع الوارد
        types_data = [('مذكرة داخلية', ''), ('كتاب خارجي', '')]
        cursor.executemany('INSERT OR IGNORE INTO incoming_types (type_name, description) VALUES (?, ?)', types_data)

        # أنواع الصادر
        types_data = [('سيتا', ''), ('مراسلات إيميل', '')]
        cursor.executemany('INSERT OR IGNORE INTO outgoing_types (type_name, description) VALUES (?, ?)', types_data)

        # جهات الوارد/الصادر
        sources_data = [('وزارة المالية', ''), ('البلدية', '')]
        cursor.executemany('INSERT OR IGNORE INTO incoming_sources (source_name, description) VALUES (?, ?)', sources_data)
        cursor.executemany('INSERT OR IGNORE INTO outgoing_destinations (destination_name, description) VALUES (?, ?)', sources_data)
        
        # اختصاصات
        specializations_data = [('المالية', ''), ('القانونية', '')]
        cursor.executemany('INSERT OR IGNORE INTO specializations (specialization_name, description) VALUES (?, ?)', specializations_data)

        # موظفين
        employees_data = [
            ('أحمد محمد', 'مدير قسم', '2024-01-01', None),
            ('فاطمة علي', 'موظف أرشيف', '2023-11-01', None)
        ]
        # التحقق من عدم وجود البيانات قبل الإضافة (حيث لا يوجد UNIQUE على الاسم)
        for name, job, start_date, end_date in employees_data:
            cursor.execute("SELECT name FROM employees WHERE name = ?", (name,))
            if not cursor.fetchone():
                 cursor.execute(
                    'INSERT INTO employees (name, job_title, start_date, end_date) VALUES (?, ?, ?, ?)',
                    (name, job, start_date, end_date)
                )

    def get_dropdown_data(self, table_name, name_column):
        """جلب البيانات لملء الـ Comboboxes"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(f"SELECT {name_column} FROM {table_name} ORDER BY {name_column}")
            data = [row[0] for row in cursor.fetchall()]
            return data
        except Exception as e:
            print(f"Database Error fetching {table_name}: {e}")
            return []
        finally:
            if conn:
                conn.close()

    def get_id_by_name(self, table_name, name_column, name):
        """الحصول على ID من الاسم"""
        if not name:
            return None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(f"SELECT id FROM {table_name} WHERE {name_column} = ?", (name,))
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            print(f"Error getting ID for {name}: {e}")
            return None
        finally:
            if conn:
                conn.close()