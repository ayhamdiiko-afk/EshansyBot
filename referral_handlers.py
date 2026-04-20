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
