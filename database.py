# database.py
import sqlite3
from datetime import datetime
import os

DATABASE_NAME = "database/eshansy.db"

def init_db():
    """إنشاء جميع الجداول"""
    os.makedirs("database", exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    # جدول المستخدمين
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            full_name TEXT,
            balance REAL DEFAULT 0,
            referral_code TEXT UNIQUE,
            referred_by INTEGER DEFAULT NULL,
            mada_points INTEGER DEFAULT 0,
            total_referrals INTEGER DEFAULT 0,
            active_referrals INTEGER DEFAULT 0,
            referral_earnings REAL DEFAULT 0,
            total_deposits REAL DEFAULT 0,
            total_withdraws REAL DEFAULT 0,
            is_admin INTEGER DEFAULT 0,
            is_banned INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول المعاملات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT,
            amount REAL,
            fee REAL DEFAULT 0,
            net_amount REAL DEFAULT 0,
            method TEXT,
            status TEXT DEFAULT 'pending',
            payment_code TEXT,
            transaction_number TEXT,
            admin_approved_by INTEGER DEFAULT NULL,
            approved_at TIMESTAMP DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول أكواد الهدية
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gift_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            amount REAL,
            used_by INTEGER DEFAULT NULL,
            used_at TIMESTAMP DEFAULT NULL,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول السجلات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الإعدادات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الإحالات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer_id INTEGER,
            referred_id INTEGER UNIQUE,
            level INTEGER DEFAULT 1,
            earned REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الكاشيرا
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cashier_players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            player_id TEXT,
            player_login TEXT,
            player_email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # إضافة الإعدادات الافتراضية
    default_settings = [
        ('max_deposit', '1000000'),
        ('min_withdraw', '1000'),
        ('withdraw_fee', '5'),
        ('referral_bonus', '500'),
        ('referral_percentages', '20,15,10,5'),
        ('mada_per_100k', '30'),
        ('wheel_cost', '1'),
        ('wheel_reward', '1000'),
        ('transfer_code', 'ESHANSY2024'),
        ('bonus_enabled', 'true'),
        ('bonus_percentage', '10'),
        ('bonus_max', '5000'),
        ('gift_balance_fee', '5'),
        ('api_base_url', 'https://api.eshansy.com'),
        ('api_username', ''),
        ('api_password', ''),
        ('api_parent_id', ''),
        ('access_token', ''),
        ('refresh_token', ''),
        ('token_expiry', '')
    ]
    
    for key, value in default_settings:
        cursor.execute('INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)', (key, value))
    
    conn.commit()
    conn.close()
    print("✅ قاعدة البيانات جاهزة")

def get_db():
    return sqlite3.connect(DATABASE_NAME)

def add_log(user_id, action, details=""):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO logs (user_id, action, details) VALUES (?, ?, ?)', (user_id, action, details))
    conn.commit()
    conn.close()

def get_setting(key):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

def update_setting(key, value):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE settings SET value = ?, updated_at = CURRENT_TIMESTAMP WHERE key = ?', (value, key))
    conn.commit()
    conn.close()
