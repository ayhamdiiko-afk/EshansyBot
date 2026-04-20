# handlers/api_handlers.py
import random
import string
from database import get_db, add_log
from api_client import cashier_api

async def create_cashier_account(user_id, username):
    email = f"user{user_id}@eshansy.com"
    login = f"user_{user_id}_{random.randint(1000,9999)}"
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    
    result = await cashier_api.register_player(user_id, email, login, password)
    
    if result:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO cashier_players (user_id, player_id, player_login, player_email) VALUES (?, ?, ?, ?)",
                      (user_id, str(result), login, email))
        conn.commit()
        conn.close()
        add_log(user_id, "api_register", f"تم إنشاء حساب: {login}")
        return True, login, password
    return False, None, None

async def get_cashier_player_id(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT player_id FROM cashier_players WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None
