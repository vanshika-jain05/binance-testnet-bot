# test_connection.py

import os
from dotenv import load_dotenv

from bot.client import BinanceClient

load_dotenv()

client = BinanceClient(
    api_key=os.getenv("BINANCE_API_KEY"),
    api_secret=os.getenv("BINANCE_API_SECRET")
)

try:
    account = client.get_account()
    print("SUCCESS")
    print(account)
except Exception as e:
    print("FAILED")
    print(e)