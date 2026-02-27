from dataclasses import dataclass

@dataclass
class ExchangeAuthModel:
    api_key: str
    api_secret: str