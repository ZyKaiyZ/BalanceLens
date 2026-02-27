import os
import time
from dotenv import load_dotenv

from models.exchangeAuthModel import ExchangeAuthModel

def get_timestamp() -> str:
    """
    取得當前的 Unix 時間戳（毫秒）
    Returns:
        out (str): 當前時間戳的字符串形式
    """
    return str(int(time.time() * 1000))

def get_bybit_auth() -> ExchangeAuthModel:
    load_dotenv()
    api_key = os.getenv("BYBIT_API_KEY", "")
    api_secret = os.getenv("BYBIT_API_SECRET", "")
    return ExchangeAuthModel(api_key=api_key, api_secret=api_secret)