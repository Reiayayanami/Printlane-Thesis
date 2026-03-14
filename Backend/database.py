import sqlite3
import os
from datetime import datetime

# Path to your database file - centralized and safe
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "database.db")

print("LOADED DATABASE.PY FROM:", __file__)

def connect():
    """Establishes connection using the absolute path."""
    return sqlite3.connect(DB_PATH)

def initialize_database():
    conn = connect()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            wallet_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            student_id TEXT NOT NULL UNIQUE,
            course TEXT NOT NULL,
            balance REAL DEFAULT 0,
            pin TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
            event_type TEXT NOT NULL,
            description TEXT NOT NULL,
            details TEXT
        )
    """)

    conn.commit()
    conn.close()

# =========================================================
# LOGGING (RENAMED TO MATCH MAIN.PY)
# =========================================================
def log_event(event_type, description, details=""):
    """
    Renamed from add_log to log_event to fix ImportError/NameError
    in main.py and hardware.py.
    """
    conn = connect()
    c = conn.cursor()

    c.execute("""
        INSERT INTO logs (event_type, description, details)
        VALUES (?, ?, ?)
    """, (event_type, description, details))

    conn.commit()
    conn.close()

# =========================================================
# WALLET & BALANCE LOGIC (LOGIC PRESERVED)
# =========================================================
def update_wallet_balance(wallet_id, new_balance):
    conn = connect()
    c = conn.cursor()
    c.execute("UPDATE users SET balance = ? WHERE wallet_id = ?", (new_balance, wallet_id))
    conn.commit()
    conn.close()

def get_wallet_by_student_id(student_id):
    conn = connect()
    c = conn.cursor()
    c.execute("""
        SELECT wallet_id, name, student_id, course, balance, pin
        FROM users
        WHERE student_id = ?
    """, (student_id,))
    row = c.fetchone()
    conn.close()
    return row

# ... (rest of your existing functions like verify_admin_pin, etc.)