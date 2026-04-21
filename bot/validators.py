"""
Input validation functions for order parameters.

Every public function raises ValueError with a descriptive message on failure,
making it straightforward to surface problems to the CLI user.
"""

from typing import Optional


_VALID_SIDES = {"BUY", "SELL"}
_VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    """Validate that the trading symbol is a non-empty uppercase string.

    Args:
        symbol: The trading pair symbol (e.g. 'BTCUSDT').

    Returns:
        The validated (uppercased) symbol string.

    Raises:
        ValueError: If symbol is empty or not a string.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Symbol must be a non-empty string (e.g. 'BTCUSDT').")
    symbol = symbol.strip().upper()
    if not symbol.isalpha():
        raise ValueError(
            f"Symbol must contain only alphabetic characters. Got: '{symbol}'."
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate the order side.

    Args:
        side: Must be 'BUY' or 'SELL'.

    Returns:
        The validated side string.

    Raises:
        ValueError: If side is not BUY or SELL.
    """
    if not isinstance(side, str):
        raise ValueError("Side must be a string ('BUY' or 'SELL').")
    side = side.strip().upper()
    if side not in _VALID_SIDES:
        raise ValueError(f"Side must be one of {_VALID_SIDES}. Got: '{side}'.")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate the order type.

    Args:
        order_type: Must be 'MARKET', 'LIMIT', or 'STOP_LIMIT'.

    Returns:
        The validated order type string.

    Raises:
        ValueError: If order_type is not one of the accepted values.
    """
    if not isinstance(order_type, str):
        raise ValueError("Order type must be a string ('MARKET', 'LIMIT', or 'STOP_LIMIT').")
    order_type = order_type.strip().upper()
    if order_type not in _VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type must be one of {_VALID_ORDER_TYPES}. Got: '{order_type}'."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate that the quantity is a positive number.

    Args:
        quantity: Order quantity.

    Returns:
        The validated quantity as a float.

    Raises:
        ValueError: If quantity is not a positive number.
    """
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number. Got: '{quantity}'.")
    if quantity <= 0:
        raise ValueError(f"Quantity must be positive. Got: {quantity}.")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validate the price parameter.

    For LIMIT and STOP_LIMIT orders the price is mandatory and must be positive.
    For MARKET orders the price is ignored (returns None).

    Args:
        price: The limit price, or None.
        order_type: The order type (already validated).

    Returns:
        The validated price as a float, or None for MARKET orders.

    Raises:
        ValueError: If price is required but missing or non-positive.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number. Got: '{price}'.")
    if price <= 0:
        raise ValueError(f"Price must be positive for {order_type} orders. Got: {price}.")
    return price


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """Validate the stop price parameter.

    Required and must be positive for STOP_LIMIT orders; ignored otherwise.

    Args:
        stop_price: The stop trigger price, or None.
        order_type: The order type (already validated).

    Returns:
        The validated stop price as a float, or None.

    Raises:
        ValueError: If stop_price is required but missing or non-positive.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValueError("Stop price is required for STOP_LIMIT orders.")
    try:
        stop_price = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price must be a number. Got: '{stop_price}'.")
    if stop_price <= 0:
        raise ValueError(f"Stop price must be positive. Got: {stop_price}.")
    return stop_price


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """Run all validations and return a cleaned parameter dictionary.

    Args:
        symbol: Trading pair symbol.
        side: 'BUY' or 'SELL'.
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.
        quantity: Order quantity.
        price: Limit price (required for LIMIT / STOP_LIMIT).
        stop_price: Stop trigger price (required for STOP_LIMIT).

    Returns:
        dict with keys: symbol, side, order_type, quantity, price, stop_price
              (price and stop_price may be None when not applicable).

    Raises:
        ValueError: On any validation failure.
    """
    validated_order_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_order_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_order_type),
        "stop_price": validate_stop_price(stop_price, validated_order_type),
    }
