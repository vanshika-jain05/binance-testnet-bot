"""
Input validation for CLI arguments before they reach the API layer.
"""

from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(ValueError):
    """Raised when user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s:
        raise ValidationError("Symbol cannot be empty.")
    if not s.isalnum():
        raise ValidationError(
            f"Symbol '{s}' contains invalid characters. Example: BTCUSDT"
        )
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(
            f"Side must be one of {VALID_SIDES}. Got: '{side}'"
        )
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Order type must be one of {VALID_ORDER_TYPES}. Got: '{order_type}'"
        )
    return t


def validate_quantity(quantity: str | float) -> float:
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a positive number. Got: '{quantity}'")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")
    return qty


def validate_price(price: str | float | None, order_type: str) -> float | None:
    """Price is required for LIMIT orders, ignored for MARKET."""
    if order_type.upper() == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders (use --price).")
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a positive number. Got: '{price}'")
        if p <= 0:
            raise ValidationError(f"Price must be greater than 0. Got: {p}")
        return p
    elif order_type.upper() == "STOP_MARKET":
        if price is None:
            raise ValidationError(
                "Stop price is required for STOP_MARKET orders (use --price)."
            )
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Stop price must be a positive number. Got: '{price}'")
        if p <= 0:
            raise ValidationError(f"Stop price must be greater than 0. Got: {p}")
        return p
    return None  # MARKET orders don't need a price


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
) -> dict:
    """
    Run all validators and return a cleaned params dict.
    Raises ValidationError on first failure.
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_qty = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "order_type": clean_type,
        "quantity": clean_qty,
        "price": clean_price,
    }
