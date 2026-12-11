"""The search index over the orders: it finds a shopper's orders, and orders by status."""

from redis.asyncio import Redis
from redisvl.index import AsyncSearchIndex
from redisvl.schema import IndexSchema

ORDER_SCHEMA = IndexSchema.from_dict(
    {
        "index": {"name": "shop:idx:orders", "prefix": "shop:order:", "storage_type": "json"},
        "fields": [
            {"name": "user_id", "type": "tag", "path": "$.user_id"},
            {"name": "status", "type": "tag", "path": "$.status"},
            {"name": "item_count", "type": "numeric", "path": "$.item_count", "attrs": {"sortable": True}},
            {"name": "total", "type": "numeric", "path": "$.total", "attrs": {"sortable": True}},
            {"name": "placed_at", "type": "numeric", "path": "$.placed_at", "attrs": {"sortable": True}},
        ],
    }
)


def order_index(redis: Redis) -> AsyncSearchIndex:
    """The search index over the orders, ready to run queries with."""

    return AsyncSearchIndex(ORDER_SCHEMA, redis_client=redis)


async def create_order_index(redis: Redis) -> None:
    """Create the search index over the orders in Redis. If an index with the same name exists, it is replaced. The order
    records themselves are not touched: the index only reads them."""

    await order_index(redis).create(overwrite=True, drop=False)
