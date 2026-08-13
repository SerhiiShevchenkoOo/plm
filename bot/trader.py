import logging
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import OrderArgs, OrderType

logger = logging.getLogger(__name__)

MIN_BET_USDC = 1.0


def place_bet(
    client: ClobClient,
    token_id: str,
    price: float,
    size_usdc: float,
) -> dict | None:
    """Places a GTC limit buy order. Returns order result or None if skipped."""
    if size_usdc < MIN_BET_USDC:
        logger.info("Bet size %.2f below minimum, skipping", size_usdc)
        return None

    order_args = OrderArgs(
        token_id=token_id,
        price=round(price, 4),
        size=size_usdc,
        side="BUY",
    )
    order = client.create_order(order_args)
    result = client.post_order(order, OrderType.GTC)
    logger.info("Order placed: %s", result)
    return result
