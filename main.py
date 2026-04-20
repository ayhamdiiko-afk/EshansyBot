#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import random
import string
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from config import TOKEN, ADMIN_IDS, FORCE_SUBSCRIBE_CHANNEL, FORCE_SUBSCRIBE_CHANNEL_URL, SUPPORT_GROUP_ID
from database import init_db, get_db, add_log, get_setting, update_setting
from api_client import cashier_api

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

init_db()

async def check_subscription(user_id, context):
    try:
        member = await context.bot.get_chat_member(FORCE_SUBSCRIBE_CHANNEL, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

def get_header(user_id, username, balance=0, mada=0):
    return f"""🏆 I CHANCY CUKOR 🏆
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
👑 المعرف: {user_id}
📛 الحساب: @{username if username else 'لا يوجد'}
💰 الرصيد: {balance} ليرة
💎 الماس: {mada}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

def get_small_header(title):
    return f"┏━━━━━━━━━━━━━━━━━━━━┓\n┃ ✨ {title} ✨\n┗━━━━━━━━━━━━━━━━━━━━┛"

BACK_BUTTON = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]])

SUB_KEYBOARD = InlineKeyboardMarkup([[
    InlineKeyboardButton("📢 اشترك في القناة", url=FORCE_SUBSCRIBE_CHANNEL_URL),
    InlineKeyboardButton("✅ تأكيد", callback_data="check_sub")
]])

def get_main_menu(is_admin=False):
    keyboard = [
        [InlineKeyboardButton("👤 حسابي", callback_data="my_account")],
        [InlineKeyboardButton("📥 شحن البوت", callback_data="charge_bot"), InlineKeyboardButton("📤 سحب من البوت", callback_data="withdraw_bot")],
        [InlineKeyboardButton("🧾 شروط وأحكام", callback_data="terms"), InlineKeyboardButton("💎 الماس", callback_data="mada"), InlineKeyboardButton("🔗 الإحالة", callback_data="referral")],
        [InlineKeyboardButton("✨ موقع ايشانسي", callback_data="website"), InlineKeyboardButton("📔 سجل المستخدم", callback_data="user_logs")],
        [InlineKeyboardButton("↪️ استرداد حوالة", callback_data="last_refund"), InlineKeyboardButton("💬 الدعم", callback_data="support")],
        [InlineKeyboardButton("🗂️ مشاركة", callback_data="share"), InlineKeyboardButton("🔑 حسابي", callback_data="user_account_info"), InlineKeyboardButton("🎁 اهداء", callback_data="gift_balance")],
        [InlineKeyboardButton("🎡 عجلة حظ", callback_data="lucky_wheel")],
        [InlineKeyboardButton("🎉 كود هدية", callback_data="gift_code")],
    ]
    if is_admin:
        keyboard.append([InlineKeyboardButton("👑 لوحة الأدمن", callback_data="admin_panel")])
    return InlineKeyboardMarkup(keyboard)

def get_account_menu(has_account=False):
    if has_account:
        keyboard = [
            [InlineKeyboardButton("💰 شحن حساب", callback_data="charge_acc"), InlineKeyboardButton("💸 سحب من حساب", callback_data="withdraw_acc")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
        ]
    else:
        keyboard = [
            [InlineKeyboardButton("✅ إنشاء حساب", callback_data="create_account")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
        ]
    return InlineKeyboardMarkup(keyboard)

def get_charge_methods():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💶 شام كاش سوري", callback_data="charge_sham_sy")],
        [InlineKeyboardButton("💵 شام كاش دولار", callback_data="charge_sham_usd")],
        [InlineKeyboardButton("💳 سريتيل كاش", callback_data="charge_seretel")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def get_withdraw_methods():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💶 شام كاش سوري", callback_data="withdraw_sham_sy")],
        [InlineKeyboardButton("💵 شام كاش دولار", callback_data="withdraw_sham_usd")],
        [InlineKeyboardButton("💳 سريتيل كاش", callback_data="withdraw_seretel")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def get_referral_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 رابط الإحالة", callback_data="ref_link")],
        [InlineKeyboardButton("👥 عدد المحيلين", callback_data="ref_count")],
        [InlineKeyboardButton("💰 أرباحي", callback_data="ref_earn")],
        [InlineKeyboardButton("ℹ️ معلومات", callback_data="ref_info")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def get_admin_panel():
    keyboard = [
        [InlineKeyboardButton("✅ إدارة الشحنات", callback_data="admin_deposits")],
        [InlineKeyboardButton("💰 إدارة السحوبات", callback_data="admin_withdraws")],
        [InlineKeyboardButton("💬 لوحة الدعم", callback_data="admin_support")],
        [InlineKeyboardButton("⚙️ إعدادات", callback_data="admin_settings")],
        [InlineKeyboardButton("📊 تقارير", callback_data="admin_reports")],
        [InlineKeyboardButton("📜 السجلات", callback_data="admin_logs")],
        [InlineKeyboardButton("👥 المستخدمين", callback_data="admin_users")],
        [InlineKeyboardButton("🎁 أكواد الهدية", callback_data="admin_gifts")],
        [InlineKeyboardButton("🔌 إعدادات API", callback_data="admin_api_settings")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_api_settings_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📡 تعيين API URL", callback_data="set_api_url")],
        [InlineKeyboardButton("👤 تعيين Username", callback_data="set_api_username")],
        [InlineKeyboardButton("🔑 تعيين Password", callback_data="set_api_password")],
        [InlineKeyboardButton("👨‍👦 تعيين Parent ID", callback_data="set_api_parent_id")],
        [InlineKeyboardButton("🔌 اختبار الاتصال", callback_data="test_api_connection")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    username = user.username or user.first_name
    
    if not await check_subscription(user_id, context):
        await update.message.reply_text(
            f"🏆 I CHANCY CUKOR 🏆\n\n"
            f"🙂 مرحباً بك {user.first_name}\n\n"
            f"🔐 يرجى الاشتراك في القناة أولاً:\n"
            f"🔗 {FORCE_SUBSCRIBE_CHANNEL_URL}\n\n"
            f"✨ بعد الاشتراك، اضغط على تأكيد",
            reply_markup=SUB_KEYBOARD
        )
        return
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    if not cursor.fetchone():
        ref_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        cursor.execute('INSERT INTO users (user_id, username, full_name, referral_code) VALUES (?, ?, ?, ?)',
                      (user_id, user.username, user.first_name, ref_code))
        conn.commit()
        add_log(user_id, "start", "مستخدم جديد")
    
    cursor.execute("SELECT balance, mada_points, username FROM users WHERE user_id = ?", (user_id,))
    user_data = cursor.fetchone()
    balance = user_data[0] if user_data else 0
    mada = user_data[1] if user_data else 0
    username = user_data[2] if user_data else user.username
    conn.close()
    
    header = get_header(user_id, username, balance, mada)
    is_admin = user_id in ADMIN_IDS
    await update.message.reply_text(header, reply_markup=get_main_menu(is_admin))

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data
    is_admin = user_id in ADMIN_IDS
    username = query.from_user.username or query.from_user.first_name
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT balance, mada_points, username FROM users WHERE user_id = ?", (user_id,))
    user_data = cursor.fetchone()
    balance = user_data[0] if user_data else 0
    mada = user_data[1] if user_data else 0
    username = user_data[2] if user_data else username
    conn.close()
    
    header = get_header(user_id, username, balance, mada)
    
    if data == "check_sub":
        if await check_subscription(user_id, context):
            await query.edit_message_text(header, reply_markup=get_main_menu(is_admin))
        else:
            await query.answer("لم تشترك بعد!", show_alert=True)
        return
    
    if data == "back_to_main":
        await query.edit_message_text(header, reply_markup=get_main_menu(is_admin))
        return
    
    if data == "admin_panel" and is_admin:
        await query.edit_message_text("👑 لوحة الأدمن", reply_markup=get_admin_panel())
        return
    
    if data == "admin_api_settings" and is_admin:
        await query.edit_message_text("🔌 إعدادات API كاشيرا", reply_markup=get_api_settings_menu())
        return
    
    if data in ["admin_deposits", "admin_withdraws", "admin_support", "admin_settings", "admin_reports", "admin_logs", "admin_users", "admin_gifts"] and is_admin:
        await query.edit_message_text("📋 قيد التطوير", reply_markup=get_admin_panel())
        return
    
    if data == "my_account":
        cursor.execute("SELECT player_id FROM cashier_players WHERE user_id = ?", (user_id,))
        has_account = cursor.fetchone() is not None
        await query.edit_message_text("👤 حسابي\nاختر أحد الخيارات:", reply_markup=get_account_menu(has_account))
        return
    
    if data == "create_account":
        await query.edit_message_text("⏳ جاري إنشاء حسابك...")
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
            await query.edit_message_text(
                f"✅ تم إنشاء حسابك في كاشيرا!\n\n"
                f"📝 اسم المستخدم: {login}\n"
                f"🔑 كلمة المرور: {password}\n\n"
                f"⚠️ احفظها في مكان آمن.",
                reply_markup=get_account_menu(True)
            )
        else:
            await query.edit_message_text("❌ فشل إنشاء الحساب", reply_markup=get_account_menu(False))
        return
    
    if data == "charge_bot":
        await query.edit_message_text("💳 اختر طريقة الشحن:", reply_markup=get_charge_methods())
        return
    
    if data == "withdraw_bot":
        await query.edit_message_text("💰 اختر طريقة السحب:", reply_markup=get_withdraw_methods())
        return
    
    if data in ["charge_sham_sy", "charge_sham_usd", "charge_seretel"]:
        m = {"charge_sham_sy":"شام كاش سوري","charge_sham_usd":"شام كاش دولار","charge_seretel":"سريتيل كاش"}
        context.user_data['awaiting_charge'] = True
        context.user_data['charge_method'] = m[data]
        await query.edit_message_text("💰 أرسل المبلغ:", reply_markup=BACK_BUTTON)
        return
    
    if data in ["withdraw_sham_sy", "withdraw_sham_usd", "withdraw_seretel"]:
        m = {"withdraw_sham_sy":"شام كاش سوري","withdraw_sham_usd":"شام كاش دولار","withdraw_seretel":"سريتيل كاش"}
        context.user_data['awaiting_withdraw'] = True
        context.user_data['withdraw_method'] = m[data]
        await query.edit_message_text("💰 أرسل المبلغ:", reply_markup=BACK_BUTTON)
        return
    
    if data == "gift_code":
        await query.edit_message_text("🎁 أرسل الكود:", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_gift'] = True
        return
    
    if data == "referral":
        await query.edit_message_text("🔗 نظام الإحالة", reply_markup=get_referral_menu())
        return
    
    if data == "ref_link":
        bot = context.bot.username
        await query.edit_message_text(f"🔗 رابطك:\nhttps://t.me/{bot}?start=ref", reply_markup=get_referral_menu())
        return
    
    if data == "ref_count":
        await query.edit_message_text("👥 عدد المحيلين: 0", reply_markup=get_referral_menu())
        return
    
    if data == "ref_earn":
        await query.edit_message_text("💰 أرباحك: 0", reply_markup=get_referral_menu())
        return
    
    if data == "ref_info":
        await query.edit_message_text("📢 20% لأول 3\n15% للـ5 التاليين\n10% للـ5 التاليين\n5% للباقي", reply_markup=get_referral_menu())
        return
    
    if data == "mada":
        await query.edit_message_text(f"💎 نقاط الماس: {mada}", reply_markup=BACK_BUTTON)
        return
    
    if data == "lucky_wheel":
        if mada < 1:
            await query.edit_message_text("🎡 لا توجد نقاط كافية", reply_markup=BACK_BUTTON)
            return
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET mada_points = mada_points - 1, balance = balance + 1000 WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        await query.edit_message_text("🎉 تهانينا! ربحت 1000 ليرة", reply_markup=BACK_BUTTON)
        return
    
    if data == "terms":
        await query.edit_message_text("📜 الشروط والأحكام", reply_markup=BACK_BUTTON)
        return
    
    if data == "website":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🌐 زيارة الموقع", url="https://www.ichancy.com/ar")],[InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]])
        await query.edit_message_text("✨ موقع Ichancy", reply_markup=kb)
        return
    
    if data == "share":
        bot = context.bot.username
        await query.edit_message_text(f"📤 شارك البوت:\nhttps://t.me/{bot}", reply_markup=BACK_BUTTON)
        return
    
    if data == "last_refund":
        await query.edit_message_text("↪️ استرداد آخر حوالة\nيرجى التواصل مع الدعم.", reply_markup=BACK_BUTTON)
        return
    
    if data == "user_logs":
        await query.edit_message_text("📔 لا توجد معاملات سابقة", reply_markup=BACK_BUTTON)
        return
    
    if data == "gift_balance":
        await query.edit_message_text("🎁 أرسل: ID المبلغ (مثال: 123456789 500)", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_gift_balance'] = True
        return
    
    if data == "user_account_info":
        await query.edit_message_text(f"🔑 معلومات حسابك\n\n🆔 المعرف: {user_id}\n💰 الرصيد: {balance} ليرة\n💎 الماس: {mada}", reply_markup=BACK_BUTTON)
        return
    
    if data == "support":
        await query.edit_message_text("💬 أرسل رسالتك:", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_support'] = True
        return
    
    if data == "charge_acc":
        await query.edit_message_text("💰 أرسل المبلغ:", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_charge_acc'] = True
        return
    
    if data == "withdraw_acc":
        await query.edit_message_text("💰 أرسل المبلغ:", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_withdraw_acc'] = True
        return

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    if not await check_subscription(user_id, context):
        await update.message.reply_text(f"اشترك أولاً:\n{FORCE_SUBSCRIBE_CHANNEL_URL}", reply_markup=SUB_KEYBOARD)
        return
    
    if context.user_data.get('awaiting_gift'):
        await update.message.reply_text(f"🎉 تم تفعيل الكود! +1000 ليرة", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_gift'] = False
        return
    
    if context.user_data.get('awaiting_charge'):
        method = context.user_data.get('charge_method', 'غير معروف')
        await update.message.reply_text(f"✅ طلب شحن {text} ليرة عبر {method}\nسيتم مراجعته", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_charge'] = False
        context.user_data.pop('charge_method', None)
        return
    
    if context.user_data.get('awaiting_withdraw'):
        method = context.user_data.get('withdraw_method', 'غير معروف')
        await update.message.reply_text(f"✅ طلب سحب {text} ليرة عبر {method}\nسيتم مراجعته", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_withdraw'] = False
        context.user_data.pop('withdraw_method', None)
        return
    
    if context.user_data.get('awaiting_gift_balance'):
        await update.message.reply_text(f"✅ تم إهداء الرصيد", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_gift_balance'] = False
        return
    
    if context.user_data.get('awaiting_support'):
        try:
            await context.bot.send_message(SUPPORT_GROUP_ID, f"📩 رسالة من المستخدم {user_id}:\n\n{text}")
            await update.message.reply_text("✅ تم إرسال رسالتك للدعم", reply_markup=BACK_BUTTON)
        except:
            await update.message.reply_text("❌ حدث خطأ في الإرسال", reply_markup=BACK_BUTTON)
        context.user_data['awaiting_support'] = False
        return
    
    if context.user_data.get('awaiting_charge_acc'):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT player_id FROM cashier_players WHERE user_id = ?", (user_id,))
        player = cursor.fetchone()
        if player:
            success, result = await cashier_api.deposit_to_player(int(player[0]), float(text))
            if success:
                cursor.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (float(text), user_id))
                conn.commit()
                await update.message.reply_text(f"✅ تم تحويل {text} ليرة إلى الكاشيرا", reply_markup=BACK_BUTTON)
            else:
                await update.message.reply_text(f"❌ فشل: {result}", reply_markup=BACK_BUTTON)
        else:
            await update.message.reply_text("❌ لا يوجد حساب كاشيرا. قم بإنشاء حساب أولاً", reply_markup=BACK_BUTTON)
        conn.close()
        context.user_data['awaiting_charge_acc'] = False
        return
    
    if context.user_data.get('awaiting_withdraw_acc'):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT player_id FROM cashier_players WHERE user_id = ?", (user_id,))
        player = cursor.fetchone()
        if player:
            success, result = await cashier_api.withdraw_from_player(int(player[0]), float(text))
            if success:
                cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (float(text), user_id))
                conn.commit()
                await update.message.reply_text(f"✅ تم سحب {text} ليرة من الكاشيرا", reply_markup=BACK_BUTTON)
            else:
                await update.message.reply_text(f"❌ فشل: {result}", reply_markup=BACK_BUTTON)
        else:
            await update.message.reply_text("❌ لا يوجد حساب كاشيرا. قم بإنشاء حساب أولاً", reply_markup=BACK_BUTTON)
        conn.close()
        context.user_data['awaiting_withdraw_acc'] = False
        return
    
    await update.message.reply_text("❌ استخدم الأزرار الموجودة", reply_markup=BACK_BUTTON)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🚀 I CHANCY CUKOR يعمل...")
    app.run_polling()

if __name__ == "__main__":
    main()
