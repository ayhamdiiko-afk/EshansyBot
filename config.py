# config.py
import os

# ========== توكن البوت ==========
TOKEN = "8253770871:AAHMHINf4oMvups16G1jgLLAaTB_J1wm5gQ"

# ========== معرفات الأدمن ==========
ADMIN_IDS = [8614287147]

# ========== قناة الاشتراك الإجباري ==========
FORCE_SUBSCRIBE_CHANNEL = "@Cukorrobert"
FORCE_SUBSCRIBE_CHANNEL_URL = "https://t.me/Cukorrobert"

# ========== مجموعات الدعم ==========
SUPPORT_GROUP_ID = -1003982638172
ALERTS_GROUP_ID = -1003919822680
TRANSACTIONS_GROUP_ID = -1003846796179
REPORTS_GROUP_ID = -1003921354788

# ========== إعدادات قاعدة البيانات ==========
DATABASE_NAME = "database/eshansy.db"

# ========== إعدادات النظام ==========
DEFAULT_SETTINGS = {
    'max_deposit': '1000000',
    'min_withdraw': '1000',
    'withdraw_fee': '5',
    'referral_bonus': '500',
    'referral_percentages': '20,15,10,5',
    'mada_per_100k': '30',
    'wheel_cost': '1',
    'wheel_reward': '1000',
    'transfer_code': 'ESHANSY2024',
    'bonus_enabled': 'true',
    'bonus_percentage': '10',
    'bonus_max': '5000',
    'gift_balance_fee': '5'
}

# ========== إعدادات API كاشيرا ==========
API_BASE_URL = "https://api.eshansy.com"
