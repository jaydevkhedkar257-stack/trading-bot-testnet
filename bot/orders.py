"""
Order placement logic.

Translates validated CLI input into the parameters python-binance expects
and formats responses for display. Keeps Binance-specific request-shaping
out of the CLI layer, and validation out of the client layer.
"""
import logging

from bot.client import BinanceFuturesTestnetClient
from bot.validators import validate_order_params

logger = logging.getLogger("trading_bot")


class OrderService:
    def __init__(self, client: BinanceFuturesTestnetClient):
        self.client = client

    def place_order(
        self,
        symbol,
        side,
        order_type,
        quantity,
        price=None,
        stop_price=None,
        time_in_force="GTC",
    ):
        """Validate input, place the order, print + return the response."""
        params = validate_order_params(symbol, side, order_type, quantity, price, stop_price)

        request_kwargs = {
            "symbol": params["symbol"],
            "side": params["side"],
            "type": params["order_type"],
            "quantity": params["quantity"],
        }

        if params["order_type"] == "LIMIT":
            request_kwargs["price"] = params["price"]
            request_kwargs["timeInForce"] = time_in_force
        elif params["order_type"] == "STOP":
            # Stop-Limit needs both a trigger price (stopPrice) and the
            # limit price to execute at once triggered.
            request_kwargs["price"] = params["price"]
            request_kwargs["stopPrice"] = params["stop_price"]
            request_kwargs["timeInForce"] = time_in_force

        self._print_request_summary(request_kwargs)
        response = self.client.create_order(**request_kwargs)
        self._print_response_summary(response)
        return response

    @staticmethod
    def _print_request_summary(request_kwargs):
        print("\n--- Order Request ---")
        for key, value in request_kwargs.items():
            print(f"{key}: {value}")

    @staticmethod
    def _print_response_summary(response):
        print("\n--- Order Response ---")
        print(f"orderId: {response.get('orderId')}")
        print(f"status: {response.get('status')}")
        print(f"executedQty: {response.get('executedQty')}")
        avg_price = response.get("avgPrice")
        if avg_price is not None:
            print(f"avgPrice: {avg_price}")
        print("Result: SUCCESS\n")
