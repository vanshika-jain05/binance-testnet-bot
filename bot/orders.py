"""
Order placement logic – sits between the CLI and the raw Binance client.

Supported order types:
  MARKET      – execute immediately at best available price
  LIMIT       – execute at a specified price (GTC by default)
  STOP_MARKET – market order triggered when price hits stopPrice (bonus)
"""

from __future__ import annotations

import logging

from .client import BinanceClient, BinanceAPIError

logger = logging.getLogger("trading_bot.orders")


def _print_summary(label: str, data: dict) -> None:
    """Pretty-print a section to stdout."""
    width = 60
    print(f"\n{'─' * width}")
    print(f"  {label}")
    print(f"{'─' * width}")
    for k, v in data.items():
        print(f"  {k:<20} {v}")
    print(f"{'─' * width}")


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict:
    """Place a MARKET order and return the Binance response."""

    request_summary = {
        "Symbol":     symbol,
        "Side":       side,
        "Order Type": "MARKET",
        "Quantity":   quantity,
    }
    _print_summary("ORDER REQUEST", request_summary)
    logger.info("Placing MARKET order | %s", request_summary)

    response = client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )

    _print_order_result(response)
    return response


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict:
    """Place a LIMIT order and return the Binance response."""

    request_summary = {
        "Symbol":       symbol,
        "Side":         side,
        "Order Type":   "LIMIT",
        "Quantity":     quantity,
        "Price":        price,
        "TimeInForce":  time_in_force,
    }
    _print_summary("ORDER REQUEST", request_summary)
    logger.info("Placing LIMIT order | %s", request_summary)

    response = client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce=time_in_force,
    )

    _print_order_result(response)
    return response


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> dict:
    """
    [BONUS] Place a STOP_MARKET order.
    Triggers a market order when the price hits `stop_price`.
    """

    request_summary = {
        "Symbol":     symbol,
        "Side":       side,
        "Order Type": "STOP_MARKET",
        "Quantity":   quantity,
        "Stop Price": stop_price,
    }
    _print_summary("ORDER REQUEST", request_summary)
    logger.info("Placing STOP_MARKET order | %s", request_summary)

    response = client.place_order(
        symbol=symbol,
        side=side,
        type="STOP_MARKET",
        quantity=quantity,
        stopPrice=stop_price,
    )

    _print_order_result(response)
    return response


def _print_order_result(response: dict) -> None:
    """Extract and display the key fields from an order response."""
    details = {
        "Order ID":    response.get("orderId", "N/A"),
        "Client ID":   response.get("clientOrderId", "N/A"),
        "Symbol":      response.get("symbol", "N/A"),
        "Status":      response.get("status", "N/A"),
        "Type":        response.get("type", "N/A"),
        "Side":        response.get("side", "N/A"),
        "Orig Qty":    response.get("origQty", "N/A"),
        "Executed Qty":response.get("executedQty", "N/A"),
        "Avg Price":   response.get("avgPrice", response.get("price", "N/A")),
    }
    _print_summary("ORDER RESPONSE", details)

    status = response.get("status", "")
    if status in ("NEW", "PARTIALLY_FILLED", "FILLED"):
        print(f"\n  ✅  Order placed successfully! Status: {status}\n")
        logger.info("Order success | orderId=%s status=%s", response.get("orderId"), status)
    else:
        print(f"\n  ⚠️  Order status: {status}\n")
        logger.warning("Unexpected order status: %s | response: %s", status, response)


def route_order(client: BinanceClient, params: dict) -> dict:
    """
    Route a validated params dict to the correct order function.

    Expected keys: symbol, side, order_type, quantity, price (optional).
    """
    order_type = params["order_type"]

    if order_type == "MARKET":
        return place_market_order(
            client,
            symbol=params["symbol"],
            side=params["side"],
            quantity=params["quantity"],
        )
    elif order_type == "LIMIT":
        return place_limit_order(
            client,
            symbol=params["symbol"],
            side=params["side"],
            quantity=params["quantity"],
            price=params["price"],
        )
    elif order_type == "STOP_MARKET":
        return place_stop_market_order(
            client,
            symbol=params["symbol"],
            side=params["side"],
            quantity=params["quantity"],
            stop_price=params["price"],
        )
    else:
        raise ValueError(f"Unsupported order type: {order_type}")
