"""
Binance Futures Testnet API client wrapper.

Handles authentication (HMAC-SHA256 signatures), request dispatch,
response parsing, and structured error handling.
"""

import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

from bot.logging_config import setup_logger

logger = setup_logger()

# ---------------------------------------------------------------------------
# Custom exception
# ---------------------------------------------------------------------------

class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response body.

    Attributes:
        code: Binance numeric error code (e.g. -1102).
        msg:  Human-readable error message from the API.
    """

    def __init__(self, code: int, msg: str) -> None:
        self.code = code
        self.msg = msg
        super().__init__(f"API Error {code}: {msg}")


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

class BinanceTestnetClient:
    """Thin wrapper around the Binance Futures Testnet REST API (USDT-M).

    Args:
        api_key: Testnet API key.  Falls back to the BINANCE_TESTNET_API_KEY
                 environment variable (loaded from a .env file).
        api_secret: Testnet API secret.  Falls back to the
                    BINANCE_TESTNET_API_SECRET environment variable.
    """

    BASE_URL = "https://testnet.binancefuture.com"
    RECV_WINDOW = 5000  # milliseconds

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
    ) -> None:
        load_dotenv()

        import os

        self.api_key: str = api_key or os.getenv("BINANCE_TESTNET_API_KEY", "")
        self.api_secret: str = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET", "")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API key and secret are required. "
                "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET in your .env file."
            )

        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self.api_key})
        logger.debug("BinanceTestnetClient initialised (key=...%s)", self.api_key[-6:])

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _generate_signature(self, query_string: str) -> str:
        """Create an HMAC-SHA256 signature for the given query string.

        Args:
            query_string: The URL-encoded parameter string to sign.

        Returns:
            Hex-encoded signature string.
        """
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """Send an HTTP request to the Binance Futures Testnet API.

        Args:
            method: HTTP method ('GET' or 'POST').
            endpoint: API path (e.g. '/fapi/v1/order').
            params: Query / body parameters.
            signed: Whether to attach timestamp + signature.

        Returns:
            Parsed JSON response as a dict.

        Raises:
            BinanceAPIError: If the API returns an error body.
            ConnectionError: On network-level failures.
            TimeoutError: If the request exceeds the timeout.
        """
        url = f"{self.BASE_URL}{endpoint}"
        params = dict(params or {})

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = self.RECV_WINDOW

        # Build query string for logging *before* adding signature
        loggable_params = {k: v for k, v in params.items()}
        logger.debug(
            "Sending %s request to %s with params: %s",
            method.upper(),
            endpoint,
            loggable_params,
        )

        if signed:
            query_string = urlencode(params)
            signature = self._generate_signature(query_string)
            params["signature"] = signature

        try:
            response = self._session.request(
                method=method.upper(),
                url=url,
                params=params if method.upper() == "GET" else None,
                data=params if method.upper() == "POST" else None,
                timeout=10,
            )
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise TimeoutError(f"Request to {endpoint} timed out after 10 seconds.") from exc
        except requests.exceptions.ConnectionError as exc:
            logger.error("Connection failed: %s", exc)
            raise ConnectionError(f"Connection to {url} failed: {exc}") from exc
        except requests.exceptions.RequestException as exc:
            logger.error("Request error: %s", exc)
            raise ConnectionError(f"Request error: {exc}") from exc

        logger.debug("Response [%s]: %s", response.status_code, response.text)

        # Attempt to parse JSON
        try:
            data = response.json()
        except ValueError:
            data = {}

        # Binance error bodies contain 'code' and 'msg'
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            # Negative codes are errors; some success payloads carry code=200
            if int(data["code"]) < 0:
                api_err = BinanceAPIError(int(data["code"]), data.get("msg", "Unknown error"))
                logger.error(str(api_err))
                raise api_err

        # Raise for non-2xx that we didn't already catch via API body
        if not response.ok:
            error_msg = data.get("msg", response.text) if isinstance(data, dict) else response.text
            api_err = BinanceAPIError(response.status_code, error_msg)
            logger.error(str(api_err))
            raise api_err

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_exchange_info(self) -> Dict[str, Any]:
        """Fetch exchange information (public, no auth required).

        Returns:
            dict with exchange metadata, symbol rules, etc.
        """
        return self._make_request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: Optional[str] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Place a new order on Binance Futures Testnet.

        Args:
            symbol: Trading pair (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            order_type: Binance order type string (e.g. 'MARKET', 'LIMIT', 'STOP').
            quantity: Order quantity.
            price: Limit price (required for LIMIT / STOP).
            time_in_force: Time-in-force policy (e.g. 'GTC').
            stop_price: Stop trigger price (required for STOP).

        Returns:
            dict with the full order response from Binance.
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if price is not None:
            params["price"] = price
        if time_in_force is not None:
            params["timeInForce"] = time_in_force
        if stop_price is not None:
            params["stopPrice"] = stop_price

        return self._make_request("POST", "/fapi/v1/order", params=params)
