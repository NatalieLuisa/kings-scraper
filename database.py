"""
Database handler for storing judgment records
"""

import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Connect to SQLite database"""
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        print(f"✅ Connected to database: {self.db_name}")
    
    def create_tables(self):
        """Create tables if they don't exist"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS judgments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                control_number TEXT,
                docketing_date TEXT,
                effective_date TEXT,
                type TEXT,
                county TEXT,
                court TEXT,
                index_number TEXT,
                amount TEXT,
                debtor_name TEXT,
                debtor_first_name TEXT,
                debtor_last_name TEXT,
                debtor_street_address TEXT,
                debtor_address_1 TEXT,
                debtor_address_2 TEXT,
                debtor_city TEXT,
                debtor_state TEXT,
                debtor_zip_code TEXT,
                creditor_name TEXT,
                creditor_first_name TEXT,
                creditor_last_name TEXT,
                creditor_street_address TEXT,
                creditor_address_1 TEXT,
                creditor_address_2 TEXT,
                creditor_city TEXT,
                creditor_state TEXT,
                creditor_zip_code TEXT,
                creditor_attorney_name TEXT,
                creditor_attorney_street_address TEXT,
                creditor_attorney_city TEXT,
                creditor_attorney_zip_code TEXT,
                satisfaction_info_type TEXT,
                satisfaction_info_date TEXT,
                satisfaction_info_sheriff_execution TEXT,
                satisfaction_info_oper_id TEXT,
                remarks TEXT,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(control_number)
            )
        """)
        self.conn.commit()
        print("✅ Database tables ready")
    
    def insert_judgment(self, data):
        """Insert a single judgment record"""
        try:
            self.cursor.execute("""
                INSERT OR REPLACE INTO judgments (
                    control_number, docketing_date, effective_date, type, county, court,
                    index_number, amount, debtor_name, debtor_first_name, debtor_last_name,
                    debtor_street_address, debtor_address_1, debtor_address_2,
                    debtor_city, debtor_state, debtor_zip_code,
                    creditor_name, creditor_first_name, creditor_last_name,
                    creditor_street_address, creditor_address_1, creditor_address_2,
                    creditor_city, creditor_state, creditor_zip_code,
                    creditor_attorney_name, creditor_attorney_street_address,
                    creditor_attorney_city, creditor_attorney_zip_code,
                    satisfaction_info_type, satisfaction_info_date,
                    satisfaction_info_sheriff_execution, satisfaction_info_oper_id, remarks
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('control_number'),
                data.get('docketing_date'),
                data.get('effective_date'),
                data.get('type'),
                data.get('county'),
                data.get('court'),
                data.get('index_number'),
                data.get('amount'),
                data.get('debtor_name'),
                data.get('debtor_first_name'),
                data.get('debtor_last_name'),
                data.get('debtor_street_address'),
                data.get('debtor_address_1'),
                data.get('debtor_address_2'),
                data.get('debtor_city'),
                data.get('debtor_state'),
                data.get('debtor_zip_code'),
                data.get('creditor_name'),
                data.get('creditor_first_name'),
                data.get('creditor_last_name'),
                data.get('creditor_street_address'),
                data.get('creditor_address_1'),
                data.get('creditor_address_2'),
                data.get('creditor_city'),
                data.get('creditor_state'),
                data.get('creditor_zip_code'),
                data.get('creditor_attorney_name'),
                data.get('creditor_attorney_street_address'),
                data.get('creditor_attorney_city'),
                data.get('creditor_attorney_zip_code'),
                data.get('satisfaction_info_type'),
                data.get('satisfaction_info_date'),
                data.get('satisfaction_info_sheriff_execution'),
                data.get('satisfaction_info_oper_id'),
                data.get('remarks')
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"❌ Error inserting record: {e}")
            return False
    
    def get_all_judgments(self):
        """Retrieve all judgments from database"""
        self.cursor.execute("""
            SELECT 
                control_number, docketing_date, effective_date, type, county, court,
                index_number, amount, debtor_name, debtor_first_name, debtor_last_name,
                debtor_street_address, debtor_address_1, debtor_address_2,
                debtor_city, debtor_state, debtor_zip_code,
                creditor_name, creditor_first_name, creditor_last_name,
                creditor_street_address, creditor_address_1, creditor_address_2,
                creditor_city, creditor_state, creditor_zip_code,
                creditor_attorney_name, creditor_attorney_street_address,
                creditor_attorney_city, creditor_attorney_zip_code,
                satisfaction_info_type, satisfaction_info_date,
                satisfaction_info_sheriff_execution, satisfaction_info_oper_id, remarks
            FROM judgments
            ORDER BY docketing_date DESC
        """)
        return self.cursor.fetchall()
    
    def get_record_count(self):
        """Get total number of records"""
        self.cursor.execute("SELECT COUNT(*) FROM judgments")
        return self.cursor.fetchone()[0]
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("✅ Database connection closed")