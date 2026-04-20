# utils/safety.py
import asyncio
import traceback
import logging
from functools import wraps
from datetime import datetime, timedelta
from database import add_log

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== التحقق من صحة المبلغ ==========
def validate_amount(amount):
    """التحقق من صحة المبلغ المدخل"""
    try:
        amount = float(amount)
        if amount <= 0:
            return False, "المبلغ يجب أن يكون أكبر من 0"
        if amount > 10000000:
            return False, "المبلغ كبير جداً (الحد الأقصى 10,000,000)"
        return True, amount
    except ValueError:
        return False, "الرجاء إدخال رقم صحيح"

# ========== التحقق من صحة معرف المستخدم ==========
def validate_user_id(user_id):
    """التحقق من صحة معرف المستخدم"""
    try:
        user_id = int(user_id)
        if user_id <= 0:
            return False, "معرف مستخدم غير صالح"
        return True, user_id
    except ValueError:
        return False, "الرجاء إدخال معرف مستخدم صحيح"

# ========== نظام إعادة المحاولة التلقائي ==========
def retry_on_failure(max_retries=3, delay=1):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    if attempt < max_retries - 1:
                        await asyncio.sleep(delay * (attempt + 1))
                        logger.warning(f"إعادة محاولة {func.__name__} (محاولة {attempt + 2}/{max_retries})")
                    else:
                        logger.error(f"فشل {func.__name__} بعد {max_retries} محاولات: {str(e)}")
                        add_log(0, "retry_failed", f"{func.__name__}: {str(e)}")
            raise last_error
        return wrapper
    return decorator

# ========== دالة معالجة الأخطاء العامة ==========
async def safe_execute(func, *args, **kwargs):
    try:
        return await func(*args, **kwargs)
    except Exception as e:
        logger.error(f"خطأ في {func.__name__}: {str(e)}")
        add_log(0, "error", f"{func.__name__}: {str(e)}")
        return None

# ============================================================
# نظام حماية متقدم للبوت
# ============================================================

class AdvancedProtection:
    def __init__(self):
        self.failed_attempts = {}  # تتبع المحاولات الفاشلة
        self.blocked_users = {}    # المستخدمين المحظورين مؤقتاً
        self.suspicious_activity = {}  # الأنشطة المشبوهة
    
    def record_failed_attempt(self, user_id, action):
        """تسجيل محاولة فاشلة"""
        key = f"{user_id}_{action}"
        now = datetime.now()
        
        if key not in self.failed_attempts:
            self.failed_attempts[key] = []
        
        # تنظيف المحاولات القديمة (أقدم من 10 دقائق)
        self.failed_attempts[key] = [t for t in self.failed_attempts[key] if (now - t).seconds < 600]
        self.failed_attempts[key].append(now)
        
        # إذا تجاوز 5 محاولات فاشلة في 10 دقائق، احظر المستخدم مؤقتاً
        if len(self.failed_attempts[key]) >= 5:
            self.blocked_users[user_id] = now + timedelta(minutes=30)
            return True, "تم حظرك مؤقتاً لمدة 30 دقيقة بسبب كثرة المحاولات الفاشلة"
        
        return False, None
    
    def is_blocked(self, user_id):
        """التحقق مما إذا كان المستخدم محظوراً"""
        if user_id in self.blocked_users:
            if datetime.now() < self.blocked_users[user_id]:
                remaining = (self.blocked_users[user_id] - datetime.now()).seconds // 60
                return True, f"أنت محظور مؤقتاً. يتبقى {remaining} دقيقة"
            else:
                del self.blocked_users[user_id]
        return False, None
    
    def record_suspicious(self, user_id, action, details=""):
        """تسجيل نشاط مشبوه"""
        key = f"{user_id}"
        now = datetime.now()
        
        if key not in self.suspicious_activity:
            self.suspicious_activity[key] = []
        
        self.suspicious_activity[key].append({
            'time': now,
            'action': action,
            'details': details
        })
        
        # تنظيف الأنشطة القديمة
        self.suspicious_activity[key] = [a for a in self.suspicious_activity[key] if (now - a['time']).seconds < 3600]
        
        # إذا كان هناك أكثر من 10 أنشطة مشبوهة في ساعة، احظر المستخدم
        if len(self.suspicious_activity[key]) >= 10:
            self.blocked_users[user_id] = now + timedelta(hours=24)
            return True, "تم حظرك لمدة 24 ساعة بسبب نشاط مشبوه"
        
        return False, None

advanced_protection = AdvancedProtection()

# ============================================================
# نظام التحقق من صحة API
# ============================================================
def validate_api_data(api_url, username, password):
    """التحقق من صحة بيانات API"""
    if not api_url or not api_url.startswith('https://'):
        return False, "API URL يجب أن يبدأ بـ https://"
    
    if not username or len(username) < 3:
        return False, "Username يجب أن يكون 3 أحرف على الأقل"
    
    if not password or len(password) < 6:
        return False, "Password يجب أن يكون 6 أحرف على الأقل"
    
    return True, "بيانات API صالحة"

# ============================================================
# نظام النسخ الاحتياطي التلقائي للقاعدة
# ============================================================
async def auto_backup():
    """نسخ احتياطي تلقائي كل 6 ساعات"""
    while True:
        await asyncio.sleep(21600)  # 6 ساعات
        await db_protection.backup_database()
        logger.info("✅ تم إنشاء نسخة احتياطية تلقائية")

# ============================================================
# نظام مراقبة الذاكرة
# ============================================================
class MemoryMonitor:
    def __init__(self):
        self.memory_usage = []
    
    def record_memory(self):
        """تسجيل استخدام الذاكرة"""
        import psutil
        try:
            memory = psutil.virtual_memory()
            self.memory_usage.append({
                'time': datetime.now(),
                'percent': memory.percent,
                'used': memory.used // (1024 * 1024)  # MB
            })
            # الاحتفاظ بآخر 100 قياس
            if len(self.memory_usage) > 100:
                self.memory_usage.pop(0)
        except:
            pass
    
    def get_memory_status(self):
        """الحصول على حالة الذاكرة"""
        if not self.memory_usage:
            return "لا توجد بيانات"
        last = self.memory_usage[-1]
        return f"💾 استخدام الذاكرة: {last['percent']}% ({last['used']} MB)"

memory_monitor = MemoryMonitor()
