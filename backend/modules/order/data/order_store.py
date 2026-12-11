"""The orders in Redis. An order is one record: it holds its items, the events of what has happened to it, and its shipment and
return once it has them."""

from redisvl.query import FilterQuery
from redisvl.query.filter import Tag

from backend.lib.redis_client import redis_client
from backend.modules.order.data.order_index import order_index

search_index = order_index(redis_client)

MAXIMUM_ORDERS = 100


async def save_order(order: dict) -> None:
    """Write a new order to Redis, under its order id."""

    await redis_client.json().set(f"shop:order:{order["order_id"]}", "$", order)


async def find_order(order_id: int) -> dict | None:
    """The order with this id, or None when there is no such order."""

    return await redis_client.json().get(f"shop:order:{order_id}")


async def list_orders(user_id: str) -> list[dict]:
    """The shopper's orders, newest first."""

    return await search_index.query(FilterQuery(Tag("user_id") == user_id, num_results=MAXIMUM_ORDERS, sort_by=("placed_at", "DESC")))


async def record_return(order_id: int, started: dict, event: dict) -> None:
    """Give the order its return, mark it returned, and add the event."""

    await redis_client.json().set(f"shop:order:{order_id}", "$.return", started)
    await redis_client.json().set(f"shop:order:{order_id}", "$.status", "returned")
    await redis_client.json().arrappend(f"shop:order:{order_id}", "$.events", event)
