from dataclasses import dataclass

@dataclass
class BalanceModel:
    exchange: str     # 交易所名稱 (例如: Bybit)
    currency: str     # 幣種 (例如: USDT, BTC)
    quantity: float   # 數量 (例如: 100.0)

    def __str__(self):
        return f"[{self.exchange}]: {self.currency} - {self.quantity:.8f}"