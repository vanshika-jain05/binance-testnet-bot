# test_order.py

import os
from dotenv import load_dotenv

from bot.client import BinanceClient

load_dotenv()

client = BinanceClient(
    api_key=os.getenv("BINANCE_API_KEY"),
    api_secret=os.getenv("BINANCE_API_SECRET")
)

response = client.place_order(
    symbol="BTCUSDT",
    side="BUY",
    type="MARKET",
    quantity="0.001"
)

print(response)