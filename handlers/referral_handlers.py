# handlers/referral_handlers.py
import random
import string
from database import get_db

async def generate_referral_code(user_id):
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return code

async def get_referral_link(context, user_id):
    bot_name = context.bot.username
    return f"https://t.me/{bot_name}?start=ref_{user_id}"
EOFcat > mada_handlers.py << 'EOF'
# handlers/mada_handlers.py
from database import get_db

async def get_mada_points(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT mada_points FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

async def add_mada_points(user_id, points):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET mada_points = mada_points + ? WHERE user_id = ?", (points, user_id))
    conn.commit()
    conn.close()
EOFcat > mada_handlers.py << 'EOF'
# handlers/mada_handlers.py
from database import get_db

async def get_mada_points(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT mada_points FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

async def add_mada_points(user_id, points):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET mada_points = mada_points + ? WHERE user_id = ?", (points, user_id))
    conn.commit()
    conn.close()
EOFcat > api_handlers.py << 'EOF'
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
EOFcat > user_handlers.py << 'EOF'
# handlers/user_handlers.py
from database import get_db, add_log

async def get_user_balance(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

async def update_user_balance(user_id, amount):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()
EOFcat > admin_handlers.py << 'EOF'
# handlers/admin_handlers.py
from database import get_db, add_log

async def get_pending_deposits():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, amount, method FROM transactions WHERE type='deposit' AND status='pending'")
    result = cursor.fetchall()
    conn.close()
    return result

async def get_pending_withdraws():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, amount, method FROM transactions WHERE type='withdraw' AND status='pending'")
    result = cursor.fetchall()
    conn.close()
    return result
