# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small Python CLI application that places Market, Limit, and (bonus)
Stop-Limit orders on the Binance Futures Testnet, with structured
client/order/validation layers, input validation, and logging of every
API request, response, and error.

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py         # Binance client wrapper (pointed at the Futures Testnet)
    orders.py          # Order placement logic (request building, response display)
    validators.py       # CLI input validation
    logging_config.py   # Logging setup (console + rotating file)
  cli.py               # CLI entry point (argparse)
  requirements.txt
  .env.example
  README.md
```

## Setup

1. **Create/log into a Binance account** and switch to **Demo Trading** at
   https://demo.binance.com (Binance retired the old standalone
   testnet.binancefuture.com site in August 2025 and merged it into Demo
   Trading — this is the current home of the futures testnet).

2. **Generate API credentials** via the account icon → API Management,
   while in Demo Trading mode. These are demo/testnet-only keys — they do
   not touch real funds.

3. **Install dependencies** (Python 3.9+):
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Set your credentials.** Copy `.env.example` to `.env` and fill in your
   testnet key/secret:
   ```bash
   cp .env.example .env
   ```
   ```
   BINANCE_API_KEY=your_testnet_api_key_here
   BINANCE_API_SECRET=your_testnet_api_secret_here
   ```
   `.env` is gitignored and never committed.

## Running the bot

Market order:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

Limit order:
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 45000
```

Stop-Limit order (bonus — third order type):
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.01 --price 44000 --stop-price 44500
```

Each run prints an order request summary, the order response
(`orderId`, `status`, `executedQty`, `avgPrice` when available), and a
success/failure message. Full request/response/error detail is written to
`logs/trading_bot.log`.

## Error handling

The CLI handles and reports, without a stack trace:
- Invalid input (bad symbol format, invalid side/type, missing/non-positive
  quantity or price) — raised as `ValidationError` before any network call.
- Missing or invalid API credentials.
- Binance API errors (e.g. insufficient testnet balance, invalid symbol,
  order rejected) via `BinanceAPIException` / `BinanceOrderException`.
- Network/unexpected failures, caught and logged rather than crashing silently.

## Assumptions

- **Futures only, USDT-M**, as specified in the task — spot trading is out
  of scope.
- **`STOP` was chosen as the bonus order type** (stop-limit: a trigger
  `stopPrice` plus a limit `price`), since it's directly supported by
  Binance Futures without extra infrastructure (unlike TWAP/Grid, which
  would need a scheduler/loop).
- Default `timeInForce` is `GTC` (Good-Til-Cancelled) for LIMIT/STOP orders,
  overridable via `--time-in-force`.
- Quantity/price precision (lot size, tick size) is assumed to match the
  symbol's exchange filters; the bot does not auto-round to a symbol's
  step size, since that data would need an extra `exchangeInfo` call not
  required by the task.
- Log files are written to `logs/trading_bot.log` (rotating, max 1MB x 3
  backups) rather than printed only to console, so a submitted log file
  can be attached as a deliverable.

## Log files

After running one MARKET and one LIMIT order (see commands above),
`logs/trading_bot.log` will contain the corresponding request, response,
and outcome for each — ready to include as the two required log file
deliverables.
