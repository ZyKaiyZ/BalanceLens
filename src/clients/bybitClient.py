import time
import hashlib
import hmac
from aiohttp import ClientSession

from clients.baseExchangeClient import BaseExchangeClient
from models.balanceModel import BalanceModel
from models.exchangeAuthModel import ExchangeAuthModel

"""
Bybit API documentation: 
https://bybit-exchange.github.io/docs/v5/guide
"""

class BybitClient(BaseExchangeClient):
    def __init__(self, session: ClientSession, auth: ExchangeAuthModel):
        self.exchange_name = "Bybit"
        self.api_key = auth.api_key
        self.api_secret = auth.api_secret
        self.api_url = "https://api.bybit.com"
        self.client_session = session

    async def fetch_balances(self) -> list[BalanceModel]:
        balances = []
        try:
            unified_balance = await self._fetch_unified_balances()
            fund_balance = await self._fetch_fund_balances()
            balances.extend(unified_balance)
            balances.extend(fund_balance)
        except Exception as e:
            print(f"[{self.exchange_name}] API 發生錯誤: {e}")
        
        return balances

    async def close(self):
        await self.client_session.close()

    def _get_signature(self, time_stamp: str, payload: str) -> str:
        """
        生成 API 請求的簽名
        Args:
            time_stamp (str): 當前時間戳（毫秒）
            payload (str): 請求參數的字符串形式
        """
        param_str = time_stamp + self.api_key + str(5000) + payload
        hash = hmac.new(bytes(self.api_secret, "utf-8"), param_str.encode("utf-8"),hashlib.sha256)
        signature = hash.hexdigest()
        return signature
    
    def _get_headers(self, payload: str) -> dict:
        """
        生成 API 請求的標頭
        Args:
            payload (str): 請求參數的字符串形式
        Returns:
            dict: 包含 API 請求所需標頭的字典
        """
        time_stamp = str(int(time.time() * 10 ** 3))
        signature = self._get_signature(time_stamp, payload)
        header = {
            'X-BAPI-API-KEY': self.api_key,
            'X-BAPI-SIGN': signature,
            'X-BAPI-TIMESTAMP': time_stamp,
            'X-BAPI-RECV-WINDOW': str(5000),
        }
        return header
    
    async def _send_request(self, method: str, end_point: str, payload: str) -> dict:
        """
        發送 API 請求並返回結果
        Args:
            method (str): HTTP 方法
            end_point (str): API 端點
            payload (str): 請求參數的字符串形式
        Returns:
            out (dict): API 的 JSON 結果
        """
        headers = self._get_headers(payload)
        request_url = self.api_url + end_point

        if method == "POST":
            headers['Content-Type'] = 'application/json'
            response = await self.client_session.post(request_url, headers=headers, data=payload)
        else:
            response = await self.client_session.get(request_url + "?" + payload, headers=headers)
        
        result = await response.json()

        return result
    
    async def _fetch_unified_balances(self) -> list[BalanceModel]:
        """
        取得 Bybit 統一帳戶的資產餘額
        Returns:
            out (list[BalanceModel]): 統一帳戶中數量大於 0 的資產餘額列表
        """
        endpoint="/v5/asset/transfer/query-account-coins-balance"
        method="GET"
        params='accountType=UNIFIED&coin=USDT'
        res = await self._send_request(method, endpoint, params)
        balances = self._filter_balances(res)
        return balances
    
    async def _fetch_fund_balances(self) -> list[BalanceModel]:
        """
        取得 Bybit 資金帳戶的資產餘額
        Returns:
            out (list[BalanceModel]): 資金帳戶中數量大於 0 的資產餘額列表
        """
        endpoint="/v5/asset/transfer/query-account-coins-balance"
        method="GET"
        params='accountType=FUND'
        res = await self._send_request(method, endpoint, params)
        balances = self._filter_balances(res)
        return balances

    def _filter_balances(self, res: dict) -> list[BalanceModel]:
        """
        過濾 API 返回的資產餘額數據，僅保留數量大於 0 的資產
        Args:
            res (dict): API 返回的原始數據
        Returns:
            out (list[BalanceModel]): 過濾後的資產餘額列表
        """
        balances: list[BalanceModel] = []
        result = res.get("result", {})
        balance_list = result.get("balance", [])
        for balance in balance_list:
            coin = balance.get("coin", "")
            walletBalance = float(balance.get("walletBalance", 0.0))
            if walletBalance > 0:
                balance = BalanceModel(exchange=self.exchange_name, currency=coin, quantity=walletBalance)
                balances.append(balance)
        return balances