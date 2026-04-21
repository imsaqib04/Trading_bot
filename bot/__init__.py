"""
trading_bot.bot package

Exposes the core components for programmatic usage:
  - BinanceTestnetClient: low-level API client
  - OrderManager:         high-level order helpers
  - validate_order_params: input validation
"""

from bot.client import BinanceTestnetClient, BinanceAPIError
from bot.orders import OrderManager
from bot.validators import validate_order_params

__all__ = [
    "BinanceTestnetClient",
    "BinanceAPIError",
    "OrderManager",
    "validate_order_params",
]
