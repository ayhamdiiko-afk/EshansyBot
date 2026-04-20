# handlers/wallet_handlers.py
import random
import string
from database import get_db, add_log, get_setting

async def handle_charge_method(query, context, user_id, method):
    await query.edit_message_text(f"💳 طريقة الشحن: {method}\n\n📝 الرجاء إدخال المبلغ:")
    context.user_data['awaiting_charge'] = True
    context.user_data['charge_method'] = method

async def handle_withdraw_method(query, context, user_id, method):
    await query.edit_message_text(f"💰 طريقة السحب: {method}\n\n📝 الرجاء إدخال المبلغ:")
    context.user_data['awaiting_withdraw'] = True
    context.user_data['withdraw_method'] = method

async def process_charge_amount(update, context, user_id, amount):
    method = context.user_data.get('charge_method', 'غير معروف')
    await update.message.reply_text(f"✅ تم استلام طلب شحن بمبلغ {amount} ليرة عبر {method}\nسيتم مراجعته.")
    context.user_data['awaiting_charge'] = False
    context.user_data.pop('charge_method', None)

async def process_withdraw_amount(update, context, user_id, amount):
    method = context.user_data.get('withdraw_method', 'غير معروف')
    await update.message.reply_text(f"✅ تم استلام طلب سحب بمبلغ {amount} ليرة عبر {method}\nسيتم مراجعته.")
    context.user_data['awaiting_withdraw'] = False
    context.user_data.pop('withdraw_method', None)

