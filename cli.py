#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
    python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 \
                  --price 48000 --stop-price 49000
"""

import argparse
import sys
import traceback

from bot.logging_config import setup_logger
from bot.validators import validate_order_params
from bot.client import BinanceTestnetClient, BinanceAPIError
from bot.orders import OrderManager

logger = setup_logger()

# ---------------------------------------------------------------------------
# ANSI colour helpers
# ---------------------------------------------------------------------------

_GREEN = "\033[92m"
_RED = "\033[91m"
_CYAN = "\033[96m"
_BOLD = "\033[1m"
_RESET = "\033[0m"


def _print_box(title: str, items: dict, colour: str = _CYAN) -> None:
    """Print a neat bordered box with key-value pairs to the console.

    Args:
        title: Box heading.
        items: Key-value pairs to display.
        colour: ANSI colour code for the border.
    """
    max_key = max(len(str(k)) for k in items) if items else 0
    lines = [f"  {str(k).ljust(max_key)}  :  {v}" for k, v in items.items()]
    width = max(len(line) for line in lines) + 2 if lines else 40
    width = max(width, len(title) + 4)

    border = colour + "+" + "-" * (width + 2) + "+" + _RESET
    title_line = colour + "| " + _BOLD + title.center(width) + _RESET + colour + " |" + _RESET

    print()
    print(border)
    print(title_line)
    print(border)
    for line in lines:
        padded = line.ljust(width)
        print(colour + "| " + _RESET + padded + colour + " |" + _RESET)
    print(border)
    print()


def _build_parser() -> argparse.ArgumentParser:
    """Construct and return the argument parser."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot — place orders from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--symbol",
        required=True,
        type=str,
        help="Trading pair symbol (e.g. BTCUSDT)",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        choices=["MARKET", "LIMIT", "STOP_LIMIT"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity (positive number)",
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        default=None,
        help="Limit price (required for LIMIT and STOP_LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        required=False,
        type=float,
        default=None,
        dest="stop_price",
        help="Stop trigger price (required for STOP_LIMIT orders)",
    )
    return parser


def main() -> None:
    """Parse CLI arguments, validate, place order, and display results."""
    parser = _build_parser()
    args = parser.parse_args()

    try:
        # ---- 1. Validate inputs ----
        validated = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        # ---- 2. Print order request summary ----
        summary = {
            "Symbol": validated["symbol"],
            "Side": validated["side"],
            "Type": validated["order_type"],
            "Quantity": validated["quantity"],
        }
        if validated["price"] is not None:
            summary["Price"] = validated["price"]
        if validated["stop_price"] is not None:
            summary["Stop Price"] = validated["stop_price"]

        _print_box("Order Request Summary", summary, _CYAN)

        # ---- 3. Create client & order manager ----
        client = BinanceTestnetClient()
        manager = OrderManager(client)

        # ---- 4. Place order ----
        order_type = validated["order_type"]
        if order_type == "MARKET":
            result = manager.create_market_order(
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
            )
        elif order_type == "LIMIT":
            result = manager.create_limit_order(
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
                price=validated["price"],
            )
        elif order_type == "STOP_LIMIT":
            result = manager.create_stop_limit_order(
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
                price=validated["price"],
                stop_price=validated["stop_price"],
            )
        else:
            raise ValueError(f"Unhandled order type: {order_type}")

        # ---- 5. Print order response ----
        _print_box("Order Response", result, _GREEN)
        print(f"{_GREEN}{_BOLD}SUCCESS{_RESET} — Order placed successfully (orderId={result.get('orderId')})")
        print()

    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        logger.debug(traceback.format_exc())
        print(f"\n{_RED}{_BOLD}FAILURE{_RESET} — Validation error: {exc}\n")
        sys.exit(1)

    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        logger.debug(traceback.format_exc())
        print(f"\n{_RED}{_BOLD}FAILURE{_RESET} — {exc}\n")
        sys.exit(1)

    except (ConnectionError, TimeoutError) as exc:
        logger.error("Network error: %s", exc)
        logger.debug(traceback.format_exc())
        print(f"\n{_RED}{_BOLD}FAILURE{_RESET} — Network error: {exc}\n")
        sys.exit(1)

    except Exception as exc:
        logger.critical("Unexpected error: %s", exc, exc_info=True)
        print(f"\n{_RED}{_BOLD}FAILURE{_RESET} — An unexpected error occurred: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
