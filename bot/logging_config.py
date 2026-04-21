"""
Logging configuration for the Binance Futures Testnet trading bot.

Configures dual-output logging:
  - Console handler at INFO level for user-facing messages
  - Rotating file handler at DEBUG level for full request/response audit trail
"""

import os
import logging
from logging.handlers import RotatingFileHandler

_LOGGER_NAME = "trading_bot"
_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
_LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
_LOG_FILE = os.path.join(_LOG_DIR, "trading_bot.log")
_MAX_BYTES = 5 * 1024 * 1024  # 5 MB
_BACKUP_COUNT = 5


def setup_logger() -> logging.Logger:
    """Create and return a fully configured logger with console and rotating file handlers.

    Returns:
        logging.Logger: Configured logger instance named 'trading_bot'.
    """
    os.makedirs(_LOG_DIR, exist_ok=True)

    logger = logging.getLogger(_LOGGER_NAME)

    # Prevent duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(_LOG_FORMAT)

    # Console handler — INFO and above
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Rotating file handler — DEBUG and above
    file_handler = RotatingFileHandler(
        _LOG_FILE,
        maxBytes=_MAX_BYTES,
        backupCount=_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
