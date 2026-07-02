#!/usr/bin/env python3
"""
CLI entry point for the trading bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 45000
    python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.01 --price 44000 --stop-price 44500
"""
import argparse
import sys

from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesTestnetClient
from bot.orders import OrderService
from bot.validators import ValidationError

from binance.exceptions import BinanceAPIException, BinanceOrderException


def parse_args():
    parser = argparse.ArgumentParser(
        description="Simplified trading bot for Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"])
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP"],
        help="STOP is the bonus stop-limit order type.",
    )
    parser.add_argument("--quantity", required=True, type=float)
    parser.add_argument(
        "--price", type=float, default=None, help="Required for LIMIT and STOP orders."
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        dest="stop_price",
        help="Required for STOP orders (the trigger price).",
    )
    parser.add_argument(
        "--time-in-force",
        default="GTC",
        dest="time_in_force",
        choices=["GTC", "IOC", "FOK"],
    )
    return parser.parse_args()


def main():
    load_dotenv()
    logger = setup_logging()
    args = parse_args()

    try:
        client = BinanceFuturesTestnetClient()
        order_service = OrderService(client)
        order_service.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
            time_in_force=args.time_in_force,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\nInput error: {exc}")
        sys.exit(1)
    except (BinanceAPIException, BinanceOrderException) as exc:
        logger.error("Binance API rejected the order: %s", exc)
        print(f"\nOrder failed (API error): {exc}")
        sys.exit(1)
    except ValueError as exc:
        # Raised by client init on missing/invalid credentials.
        logger.error("Configuration error: %s", exc)
        print(f"\nConfiguration error: {exc}")
        sys.exit(1)
    except Exception as exc:
        logger.error("Unexpected error: %s", exc)
        print(f"\nUnexpected error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
