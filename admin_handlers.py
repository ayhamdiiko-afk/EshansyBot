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
