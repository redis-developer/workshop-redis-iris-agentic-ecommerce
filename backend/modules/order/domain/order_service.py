"""Orders: placing one from the cart, and returning one."""

import random
import time

from backend.modules.cart.domain.cart_service import empty_cart, get_cart
from backend.modules.order.data.order_store import find_order, record_return, save_order

# How long after delivery an order can still be returned. The returns policy FAQ
# (backend/modules/ai/agent_playbooks/faqs/returns-policy.json) says the same: if you change one, change the other.
RETURN_WINDOW_DAYS = 30
DAY_IN_SECONDS = 24 * 3600


async def place_order(user_id: str) -> dict:
    """Turn the cart into an order and empty the cart. Raises ValueError when the cart is empty."""

    cart = await get_cart(user_id)
    if not cart["lines"]:
        raise ValueError("The cart is empty.")

    now = int(time.time())
    order = {
        "order_id": random.randint(10000, 99999),
        "user_id": user_id,
        "status": "processing",
        "item_count": cart["item_count"],
        "total": cart["total"],
        "placed_at": now,
        "items": cart["lines"],
        "events": [{"status": "placed", "at": now, "note": "Order placed"}],
    }
    await save_order(order)
    await empty_cart(user_id)
    return order


async def start_return(user_id: str, order_id: int, reason: str) -> dict:
    """Start a return for one of the shopper's orders: the order is marked returned and gets a return. Raises LookupError
    when the shopper has no such order, and ValueError when it cannot be returned."""

    order = await find_order(order_id)
    if not order or order["user_id"] != user_id:
        raise LookupError(f"There is no order {order_id}.")
    if "return" in order:
        raise ValueError(f"Order {order_id} has already been returned.")
    if order["status"] != "delivered":
        raise ValueError(f"Order {order_id} is {order['status']}: only a delivered order can be returned.")
    if time.time() > order["shipment"]["delivered_at"] + RETURN_WINDOW_DAYS * DAY_IN_SECONDS:
        raise ValueError(f"Order {order_id} was delivered more than {RETURN_WINDOW_DAYS} days ago, so it can no longer be returned.")

    now = int(time.time())
    started = {"status": "requested", "reason": reason, "refund_amount": order["total"], "requested_at": now}
    event = {"status": "return_requested", "at": now, "note": f"Return requested: {reason}"}
    await record_return(order_id, started, event)
    return {**order, "status": "returned", "return": started, "events": [*order["events"], event]}
