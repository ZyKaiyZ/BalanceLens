from abc import ABC, abstractmethod
from typing import List
from models.balanceModel import BalanceModel

class BaseExchangeClient(ABC):
    """
    交易所客戶端抽象介面
    """
    
    @abstractmethod
    async def fetch_balances(self) -> List[BalanceModel]:
        """抓取帳戶餘額並標準化回傳"""
        pass

    @abstractmethod
    async def close(self):
        """關閉與交易所的連線資源"""
        pass