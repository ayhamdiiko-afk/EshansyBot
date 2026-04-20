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
