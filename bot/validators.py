"""
Input validation for CLI order parameters.

Keeps validation logic out of the CLI and order layers so each module
stays focused on a single responsibility, per the task's "structured
code" requirement.
"""
import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,15}$")


class ValidationError(ValueError):
    """Raised when CLI-provided order parameters fail validation."""


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected a format like 'BTCUSDT'."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of {VALID_SIDES}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of {VALID_ORDER_TYPES}."
        )
    return order_type


def validate_quantity(quantity) -> float:
    if quantity is None or quantity <= 0:
        raise ValidationError("Quantity must be a positive number.")
    return quantity


def validate_price(price, order_type: str, field_name: str = "price"):
    """LIMIT and STOP orders require a positive price; MARKET does not use one."""
    if order_type in ("LIMIT", "STOP"):
        if price is None or price <= 0:
            raise ValidationError(
                f"{field_name} is required and must be positive for {order_type} orders."
            )
    return price


def validate_order_params(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Run all validations and return a normalized dict of order params."""
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)
    if order_type == "STOP":
        stop_price = validate_price(stop_price, order_type, field_name="stop_price")

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }
