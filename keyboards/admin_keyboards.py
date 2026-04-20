def get_admin_panel():
    keyboard = [
        [InlineKeyboardButton("✅ إدارة طلبات الشحن", callback_data="admin_manage_deposits")],
        [InlineKeyboardButton("💰 إدارة طلبات السحب", callback_data="admin_manage_withdraws")],
        [InlineKeyboardButton("💬 لوحة الدعم", callback_data="admin_support_panel")],
        [InlineKeyboardButton("⚙️ إعدادات النظام", callback_data="admin_system_settings")],
        [InlineKeyboardButton("🎁 إدارة البونص", callback_data="admin_bonus_settings")],
        [InlineKeyboardButton("📊 تقارير يومية", callback_data="admin_daily_reports")],
        [InlineKeyboardButton("📜 السجلات", callback_data="admin_logs")],
        [InlineKeyboardButton("👥 إدارة المستخدمين", callback_data="admin_users")],
        [InlineKeyboardButton("🎁 أكواد الهدية", callback_data="admin_gift_codes")],
        [InlineKeyboardButton("🔌 إعدادات كاشيرا API", callback_data="admin_api_settings")],  # جديد
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_api_settings_menu():
    """قائمة إعدادات API كاشيرا"""
    keyboard = [
        [InlineKeyboardButton("📝 تعيين API URL", callback_data="set_api_url")],
        [InlineKeyboardButton("👤 تعيين Username", callback_data="set_api_username")],
        [InlineKeyboardButton("🔑 تعيين Password", callback_data="set_api_password")],
        [InlineKeyboardButton("👨‍👦 تعيين Parent ID", callback_data="set_api_parent_id")],
        [InlineKeyboardButton("🔌 اختبار الاتصال", callback_data="test_api_connection")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
    ]
    return InlineKeyboardMarkup(keyboard)
