# keyboards/user_keyboards.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu(is_admin=False):
    """اللوحة الرئيسية - حسب طلبك"""
    keyboard = [
        [InlineKeyboardButton("👤 حسابي", callback_data="my_account")],
        [InlineKeyboardButton("📥 شحن البوت", callback_data="charge_bot"), InlineKeyboardButton("📤 سحب من البوت", callback_data="withdraw_bot")],
        [InlineKeyboardButton("🧾 شروط وأحكام", callback_data="terms"), InlineKeyboardButton("💎 الماس", callback_data="mada"), InlineKeyboardButton("🔗 الإحالة", callback_data="referral")],
        [InlineKeyboardButton("✨ موقع ايشانسي", callback_data="website"), InlineKeyboardButton("📔 سجل المستخدم", callback_data="user_logs")],
        [InlineKeyboardButton("↪️ استرداد حوالة", callback_data="last_refund"), InlineKeyboardButton("💬 التواصل مع الدعم", callback_data="support")],
        [InlineKeyboardButton("🗂️ مشاركة", callback_data="share"), InlineKeyboardButton("🔑 حساب مستخدم", callback_data="user_account_info"), InlineKeyboardButton("🎁 اهداء رصيد", callback_data="gift_balance")],
        [InlineKeyboardButton("🎡 عجلة الحظ", callback_data="lucky_wheel")],
        [InlineKeyboardButton("🎉 كود هدية", callback_data="gift_code")],
    ]
    if is_admin:
        keyboard.append([InlineKeyboardButton("👑 لوحة الأدمن", callback_data="admin_panel")])
    return InlineKeyboardMarkup(keyboard)

def account_submenu():
    keyboard = [
        [InlineKeyboardButton("✅ إنشاء حساب", callback_data="create_account")],
        [InlineKeyboardButton("💰 شحن حساب", callback_data="charge_my_account"), InlineKeyboardButton("💸 سحب من حساب", callback_data="withdraw_my_account")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(keyboard)

def back_button():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]])
