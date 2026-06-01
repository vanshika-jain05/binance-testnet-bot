# Binance Futures Testnet Trading Bot

A clean, structured Python CLI application to place **MARKET**, **LIMIT**, and **STOP_MARKET** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com) (USDT-M).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance REST client (signing, HTTP, error handling)
│   ├── orders.py            # Order placement logic (MARKET / LIMIT / STOP_MARKET)
│   ├── validators.py        # Input validation
│   └── logging_config.py   # Rotating file + console logger
├── logs/
│   └── trading_bot.log      # Auto-created; sample log included
├── cli.py                   # CLI entry point (argparse)
├── .env.example             # Template for credentials
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone / download the project

```bash
git clone https://github.com/YOUR_USERNAME/trading_bot.git
cd trading_bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate          # macOS / Linux
venv\Scripts\activate             # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Testnet API credentials

1. Visit [testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with your GitHub account
3. Click **API Key** → **Generate Key**
4. Copy the **API Key** and **Secret Key**

### 5. Configure credentials

```bash
cp .env.example .env
# Then open .env and fill in your keys:
#   BINANCE_API_KEY=your_key_here
#   BINANCE_API_SECRET=your_secret_here
```

---

## How to Run

### General syntax

```bash
python cli.py \
  --symbol  <SYMBOL>     \   # e.g. BTCUSDT, ETHUSDT
  --side    <BUY|SELL>   \
  --type    <MARKET|LIMIT|STOP_MARKET> \
  --quantity <qty>        \
  [--price  <price>]          # Required for LIMIT and STOP_MARKET
```

---

### Examples

#### Market BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

#### Market SELL

```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

#### Limit BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000
```

#### Limit SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

#### Stop-Market BUY *(bonus order type)*

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --price 65000
```

#### Pass credentials inline (without .env)

```bash
python cli.py \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

#### Verbose debug logging

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

---

### Sample output

```
────────────────────────────────────────────────────────────
  ORDER REQUEST
────────────────────────────────────────────────────────────
  Symbol               BTCUSDT
  Side                 BUY
  Order Type           MARKET
  Quantity             0.01
────────────────────────────────────────────────────────────

────────────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID             4074413
  Client ID            web_dK9kzRRxP1eRJdpzCx8D
  Symbol               BTCUSDT
  Status               FILLED
  Type                 MARKET
  Side                 BUY
  Orig Qty             0.01
  Executed Qty         0.01
  Avg Price            67432.10
────────────────────────────────────────────────────────────

  ✅  Order placed successfully! Status: FILLED
```

---

## Logging

Logs are written to **`logs/trading_bot.log`** (rotating, max 5 MB, 3 backups) and also printed to the console.

Each log entry format:
```
YYYY-MM-DD HH:MM:SS | LEVEL    | logger.name | message
```

The log captures:
- Every API request (params, without signature)
- Every API response (status + body excerpt)
- Validation errors and network failures
- Order success / failure with orderId

---

## Error Handling

| Situation | Behaviour |
|---|---|
| Missing price for LIMIT order | Validation error before any API call |
| Invalid symbol / side / quantity | Validation error with clear message |
| Binance API error (e.g. -2010 insufficient balance) | BinanceAPIError printed + logged |
| Network timeout | Exception caught, logged, process exits with code 1 |
| Missing API credentials | Immediate argparse error |

---

## Assumptions

- Uses the **USDT-M Futures Testnet** (`https://testnet.binancefuture.com`)
- Default `timeInForce` for LIMIT orders is **GTC** (Good Till Cancelled)
- Quantity is expressed in **base asset units** (e.g. BTC for BTCUSDT)
- No position-side selection (uses Binance default: **BOTH** / one-way mode)
- `STOP_MARKET` is the bonus third order type — it places a market order when `stopPrice` is reached
### Known Limitation

Binance Futures Testnet currently rejects STOP_MARKET orders on the
standard `/fapi/v1/order` endpoint and returns:

-4120: Order type not supported for this endpoint.
Please use the Algo Order API endpoints instead.

The application handles this error gracefully and logs the response.
MARKET and LIMIT orders are fully supported and tested.
---

## Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP client for REST API calls |
| `urllib3` | Retry logic |
| `python-dotenv` | Load credentials from `.env` |

---

## License

MIT
