import asyncio
from aiohttp import ClientSession

from utils import get_bybit_auth
from clients.bybitClient import BybitClient

async def main():
    bybit_auth = get_bybit_auth()
    
    session = ClientSession()
    bybit_client = BybitClient(session, bybit_auth)

    try:
        print("正在向 Bybit 獲取資產餘額...")
        balances = await bybit_client.fetch_balances()
        
        if not balances:
            print("目前沒有大於 0 的資產，或抓取失敗。")
            return
        for balance in balances:
            print(balance)
            
    finally:
        await bybit_client.close()

if __name__ == "__main__":
    asyncio.run(main())