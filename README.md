# Binance Futures Testnet Trading Bot

A command-line trading bot for the **Binance Futures Testnet (USDT-M)** that supports Market, Limit, and Stop-Limit orders. Built with pure Python, it provides robust input validation, structured logging, and clear console output.

> **Warning:** This bot is designed **exclusively for the Binance Futures Testnet**. Do **not** use it with real funds or production API keys.

---

## Prerequisites

- **Python 3.10+**
- A **Binance Futures Testnet** account with API credentials
- `pip` (Python package manager)

---

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd trading_bot
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv && source venv/bin/activate
```

On Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

Copy the example environment file and fill in your testnet keys:

```bash
cp .env.example .env
```

Edit `.env`:

```
BINANCE_TESTNET_API_KEY=your_testnet_api_key_here
BINANCE_TESTNET_API_SECRET=your_testnet_api_secret_here
```

### 5. Get Testnet API keys

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Navigate to **API Key** section
4. Generate a new API key and secret
5. Paste them into your `.env` file

---

## Usage

All commands are run from the project root (`trading_bot/`).

### Market Buy

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Market Sell

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### Limit Buy

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### Limit Sell

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 4000
```

### Stop-Limit Sell

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 48000 --stop-price 49000
```

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py           # Package exports
│   ├── client.py             # Binance API client wrapper
│   ├── orders.py             # Order placement logic
│   ├── validators.py         # Input validation functions
│   └── logging_config.py     # Logging setup (console + rotating file)
├── cli.py                    # CLI entry point (argparse)
├── requirements.txt          # Python dependencies
├── .env.example              # Template for API credentials
├── .gitignore                # Git ignore rules
├── README.md                 # This file
└── logs/                     # Log output directory
    └── trading_bot.log       # Auto-created rotating log file
```

---

## Assumptions

- **Testnet only** — this bot targets `https://testnet.binancefuture.com` and must not be used against the production Binance API.
- **Valid testnet credentials** — the user has generated API keys from the Binance Futures Testnet portal.
- **Default `recvWindow`** — set to **5 000 ms** to allow for reasonable clock drift.
- **GTC time-in-force** — all LIMIT and STOP_LIMIT orders use *Good Till Cancel*.
- **STOP_LIMIT mapping** — the CLI's `STOP_LIMIT` type maps to Binance's `STOP` order type, which requires both `price` and `stopPrice`.

---

## Logging

All activity is logged to two destinations:

| Destination | Level | Purpose |
|---|---|---|
| Console (`stderr`) | INFO | User-facing status messages |
| `logs/trading_bot.log` | DEBUG | Full request/response audit trail |

The file handler uses `RotatingFileHandler` (5 MB per file, 5 backups) to prevent unbounded growth.

---

## Error Handling

The bot distinguishes between four categories of errors:

| Error Type | Cause | Exit Code |
|---|---|---|
| `ValueError` | Invalid CLI inputs | 1 |
| `BinanceAPIError` | API-returned errors (e.g. insufficient balance) | 1 |
| `ConnectionError` / `TimeoutError` | Network failures | 1 |
| Unexpected exceptions | Bugs or unanticipated conditions | 1 |

All errors are logged with full tracebacks in the log file, while the console shows a clean, colour-coded **FAILURE** message.

---

## Common Issues

- API Error -2015: Ensure Futures trading permission is enabled and correct testnet keys are used.

## License

This project is provided as-is for educational and testing purposes.