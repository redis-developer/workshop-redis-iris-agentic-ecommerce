"""The cart in Redis: it lives inside the shopper's record, as cart.items, and each item holds the product's details as they
were when it was added."""

from backend.lib.redis_client import redis_client

CART_ITEMS_PATH = "$.cart.items"


async def read_items(user_id: str) -> list[dict]:
    """The items in the shopper's cart, as they are stored. An empty list when the cart has none."""

    found = await redis_client.json().get(f"shop:shopper:{user_id}", CART_ITEMS_PATH)
    return found[0] if found else []


async def write_items(user_id: str, items: list[dict]) -> None:
    """Replace the items in the shopper's cart with these. A shopper nobody has seeded gets a record the first time."""

    key = f"shop:shopper:{user_id}"
    if not await redis_client.exists(key):
        await redis_client.json().set(key, "$", {"user_id": user_id, "name": user_id.title(), "cart": {"items": []}})
    await redis_client.json().set(key, CART_ITEMS_PATH, items)
