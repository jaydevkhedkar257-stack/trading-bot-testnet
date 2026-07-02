"""
Binance Futures Testnet client wrapper.

Wraps python-binance's Client, pointed at Binance's Futures Demo Trading
base URL (demo-fapi.binance.com — the current home of what used to be the
standalone testnet.binancefuture.com site, retired by Binance in August
2025), and centralizes credential loading so the rest of the app depends
only on this module instead of touching the SDK directly. This is the
"client/API layer" called out in the task's structure requirement.
"""
import logging
import os
import time

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

logger = logging.getLogger("trading_bot")

FUTURES_TESTNET_BASE_URL = "https://demo-fapi.binance.com/fapi"


class BinanceFuturesTestnetClient:
    """Thin wrapper around python-binance configured for the Futures Testnet."""

    def __init__(self, api_key: str = None, api_secret: str = None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "Missing API credentials. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET as environment variables (see .env.example)."
            )

        self.client = Client(self.api_key, self.api_secret)
        # Redirect the futures endpoints to the testnet instead of production.
        self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL
        self._sync_server_time()
        logger.info("Initialized Binance Futures Testnet client")

    def _sync_server_time(self):
        """
        python-binance does not auto-correct for local clock drift. Binance
        signs/validates requests using a `timestamp` + `recvWindow`, so if the
        local machine's clock is even a few seconds off from Binance's
        server, every signed call fails with error -1021 ("Timestamp for this
        request is outside of the recvWindow"). We fetch the futures
        testnet's server time once at startup and store the offset so every
        subsequent signed request is corrected automatically.
        """
        try:
            server_time = self.client.futures_time()
            offset = server_time["serverTime"] - int(time.time() * 1000)
            self.client.timestamp_offset = offset
            logger.info("Synced local clock with Binance server (offset=%sms)", offset)
        except Exception as exc:
            # Don't crash startup over this - worst case, orders may still
            # fail with -1021 if drift is large, but everything else works.
            logger.warning("Could not sync server time, continuing anyway: %s", exc)

    def create_order(self, **kwargs):
        """
        Place a futures order. kwargs are passed through to python-binance's
        futures_create_order (symbol, side, type, quantity, price,
        timeInForce, stopPrice, etc.).
        """
        logger.info("Sending order request: %s", kwargs)
        try:
            response = self.client.futures_create_order(**kwargs)
            logger.info("Order response: %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API rejected the order: %s", exc)
            raise
        except Exception as exc:
            logger.error("Unexpected/network error while placing order: %s", exc)
            raise

    def get_account_balance(self):
        try:
            balances = self.client.futures_account_balance()
            logger.info("Fetched account balance")
            return balances
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API error fetching balance: %s", exc)
            raise
