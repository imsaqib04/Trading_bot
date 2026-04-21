"""
High-level order management built on top of BinanceTestnetClient.

Provides convenience methods for the three supported order types
(MARKET, LIMIT, STOP_LIMIT) and a consistent response formatter.
"""

from typing import Any, Dict

from bot.client import BinanceTestnetClient
from bot.logging_config import setup_logger

logger = setup_logger()


class OrderManager:
    """Manages order creation and response formatting.

    Args:
        client: An authenticated BinanceTestnetClient instance.
    """

    def __init__(self, client: BinanceTestnetClient) -> None:
        self.client = client

    # ------------------------------------------------------------------
    # Order creation methods
    # ------------------------------------------------------------------

    def create_market_order(
        self, symbol: str, side: str, quantity: float
    ) -> Dict[str, Any]:
        """Create a market order.

        Args:
            symbol: Trading pair (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            quantity: Order quantity.

        Returns:
            Formatted order result dict.
        """
        logger.info("Placing MARKET %s order for %s %s", side, quantity, symbol)
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity,
        )
        formatted = self.format_order_response(response)
        logger.info(
            "Market %s order placed successfully for %s %s (orderId=%s)",
            side,
            quantity,
            symbol,
            formatted.get("orderId"),
        )
        return formatted

    def create_limit_order(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> Dict[str, Any]:
        """Create a limit order with GTC time-in-force.

        Args:
            symbol: Trading pair.
            side: 'BUY' or 'SELL'.
            quantity: Order quantity.
            price: Limit price.

        Returns:
            Formatted order result dict.
        """
        logger.info(
            "Placing LIMIT %s order for %s %s @ %s",
            side,
            quantity,
            symbol,
            price,
        )
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
            time_in_force="GTC",
        )
        formatted = self.format_order_response(response)
        logger.info(
            "Limit %s order placed successfully for %s %s @ %s (orderId=%s)",
            side,
            quantity,
            symbol,
            price,
            formatted.get("orderId"),
        )
        return formatted

    def create_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
    ) -> Dict[str, Any]:
        """Create a stop-limit order (Binance type='STOP') with GTC time-in-force.

        Args:
            symbol: Trading pair.
            side: 'BUY' or 'SELL'.
            quantity: Order quantity.
            price: Limit price once triggered.
            stop_price: Trigger / stop price.

        Returns:
            Formatted order result dict.
        """
        logger.info(
            "Placing STOP_LIMIT %s order for %s %s @ price=%s stopPrice=%s",
            side,
            quantity,
            symbol,
            price,
            stop_price,
        )
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="STOP",
            quantity=quantity,
            price=price,
            time_in_force="GTC",
            stop_price=stop_price,
        )
        formatted = self.format_order_response(response)
        logger.info(
            "Stop-limit %s order placed successfully for %s %s (orderId=%s)",
            side,
            quantity,
            symbol,
            formatted.get("orderId"),
        )
        return formatted

    # ------------------------------------------------------------------
    # Response formatting
    # ------------------------------------------------------------------

    @staticmethod
    def format_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
        """Extract the most useful fields from a raw Binance order response.

        Args:
            response: Raw JSON dict returned by the API.

        Returns:
            Clean dict with: orderId, symbol, side, type, status,
            origQty, executedQty, price, avgPrice, transactTime.
        """
        return {
            "orderId": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "origQty": response.get("origQty"),
            "executedQty": response.get("executedQty"),
            "price": response.get("price"),
            "avgPrice": response.get("avgPrice", "N/A"),
            "transactTime": response.get("updateTime") or response.get("transactTime"),
        }
