#!/usr/bin/env python3
"""
cli.py – Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples:

  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit SELL
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000

  # Stop-Market BUY (bonus)
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --price 65000

  # Override credentials inline (otherwise uses .env / env vars)
  python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET --symbol ETHUSDT ...
"""

from __future__ import annotations

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logging
from bot.orders import route_order
from bot.validators import validate_all, ValidationError

# ─── Bootstrap ────────────────────────────────────────────────────────────────
load_dotenv()  # reads .env if present (API_KEY / API_SECRET)
logger = setup_logging()


# ─── Argument parsing ─────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Credentials (fall back to env vars)
    creds = parser.add_argument_group("API credentials (optional if set in .env)")
    creds.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY", ""),
        metavar="KEY",
        help="Binance testnet API key (or set BINANCE_API_KEY in .env)",
    )
    creds.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET", ""),
        metavar="SECRET",
        help="Binance testnet API secret (or set BINANCE_API_SECRET in .env)",
    )

    # Order parameters
    order = parser.add_argument_group("Order parameters")
    order.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair, e.g. BTCUSDT",
    )
    order.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL",
    )
    order.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    order.add_argument(
        "--quantity", "-q",
        required=True,
        type=float,
        help="Order quantity (in base asset, e.g. 0.01 BTC)",
    )
    order.add_argument(
        "--price", "-p",
        type=float,
        default=None,
        help="Price for LIMIT orders; stop price for STOP_MARKET (not used for MARKET)",
    )

    # Misc
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )

    return parser


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Re-init logging with user-specified level
    setup_logging(args.log_level)

    # 1. Validate credentials
    if not args.api_key or not args.api_secret:
        parser.error(
            "API key and secret are required.\n"
            "Set them via --api-key / --api-secret or in a .env file as:\n"
            "  BINANCE_API_KEY=...\n"
            "  BINANCE_API_SECRET=..."
        )

    # 2. Validate order inputs
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n  ❌  Validation error: {exc}\n")
        sys.exit(1)

    # 3. Build client
    try:
        client = BinanceClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
        )
    except ValueError as exc:
        logger.error("Client init failed: %s", exc)
        print(f"\n  ❌  {exc}\n")
        sys.exit(1)

    # 4. Place order
    try:
        route_order(client, params)
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n  ❌  {exc}\n")
        sys.exit(1)
    except BinanceAPIError as exc:
        logger.error("Binance API error [%s]: %s", exc.code, exc.message)
        print(f"\n  ❌  Binance API error {exc.code}: {exc.message}\n")
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n  ❌  Unexpected error: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
