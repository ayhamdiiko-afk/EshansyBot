# api_client.py
import aiohttp
from datetime import datetime, timedelta
from database import get_setting, update_setting, add_log
import logging
import asyncio

logger = logging.getLogger(__name__)

class CashierAPI:
    def __init__(self):
        self.base_url = None
        self.username = "CukorRobert7897@gmail.nsp"
        self.password = "Ayham1122@@"
        self.parent_id = None
        self.access_token = None
        self.refresh_token = None
        self.token_expiry = None
    
    def load_credentials(self):
        # بيانات الدخول - ضع بياناتك هنا بين علامتي تنصيص
        self.base_url = "https://api.eshansy.com"
        self.username = "your_username"
        self.password = "Ayham1122@@"
        self.parent_id = "2616430"
        
        # تحميل التوكن من قاعدة البيانات
        self.access_token = get_setting('access_token')
        self.refresh_token = get_setting('refresh_token')
        expiry = get_setting('token_expiry')
        self.token_expiry = datetime.fromisoformat(expiry) if expiry else None
    
    async def sign_in(self):
        self.load_credentials()
        
        if not self.username or not self.password:
            logger.error("بيانات API غير مكتملة")
            return False
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/global/api/UserApi/signIn",
                    json={"username": self.username, "password": self.password},
                    headers={"Content-Type": "application/json"},
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    data = await response.json()
                    if data.get('status') and data.get('result'):
                        result = data['result']
                        self.access_token = result.get('accessToken')
                        self.refresh_token = result.get('refreshToken')
                        self.token_expiry = datetime.now() + timedelta(hours=1)
                        update_setting('access_token', self.access_token)
                        update_setting('refresh_token', self.refresh_token)
                        update_setting('token_expiry', self.token_expiry.isoformat())
                        add_log(0, "api_signin", "تم تسجيل الدخول")
                        return True
                    return False
        except Exception as e:
            logger.error(f"خطأ: {e}")
            return False
    
    async def ensure_token(self):
        self.load_credentials()
        if not self.access_token or datetime.now() >= (self.token_expiry or datetime.now()):
            return await self.sign_in()
        return True
    
    async def register_player(self, user_id, email, login, password):
        if not await self.ensure_token():
            return None
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/global/api/UserApi/registerPlayer",
                    json={"player": {"email": email, "password": password, "parentId": self.parent_id, "login": login}},
                    headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.access_token}"},
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    data = await response.json()
                    if data.get('status') and data.get('result'):
                        return data['result']
                    return None
        except Exception as e:
            logger.error(f"خطأ: {e}")
            return None
    
    async def get_player_balance(self, player_id):
        if not await self.ensure_token():
            return None
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/global/api/UserApi/getPlayerBalanceById",
                    json={"playerId": str(player_id)},
                    headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.access_token}"},
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    data = await response.json()
                    if data.get('status') and data.get('result'):
                        balances = data['result']
                        if balances:
                            return balances[0].get('balance', 0)
                    return 0
        except Exception as e:
            logger.error(f"خطأ: {e}")
            return None
    
    async def deposit_to_player(self, player_id, amount, currency="EUR"):
        if not await self.ensure_token():
            return False, None
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/global/api/UserApi/depositToPlayer",
                    json={"amount": amount, "comment": "شحن حساب", "playerId": str(player_id), "currencyCode": currency, "currency": currency, "moneyStatus": 5},
                    headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.access_token}"},
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    data = await response.json()
                    if data.get('status') and data.get('result'):
                        return True, data['result']
                    return False, "فشل"
        except Exception as e:
            return False, str(e)
    
    async def withdraw_from_player(self, player_id, amount, currency="EUR"):
        if not await self.ensure_token():
            return False, None
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/global/api/UserApi/withdrawFromPlayer",
                    json={"amount": amount, "comment": "سحب من حساب", "playerId": str(player_id), "currencyCode": currency, "currency": currency, "moneyStatus": 5},
                    headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.access_token}"},
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    data = await response.json()
                    if data.get('status') and data.get('result'):
                        return True, data['result']
                    return False, "فشل"
        except Exception as e:
            return False, str(e)

cashier_api = CashierAPI()
