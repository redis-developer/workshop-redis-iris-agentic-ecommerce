"""A shopper's cart: what they have put aside to buy."""

from backend.modules.cart.data.cart_store import read_items, write_items
from backend.modules.product.data.product_reader import load_product


async def get_cart(user_id: str) -> dict:
    """The shopper's cart as the page shows it. Each line is a stored item with its line_total added (unit_price x quantity).

    {
        "lines": [{"product_id": 42, "name": "...", "brand": "...", "unit_price": 2795, "quantity": 2, "image_url": "...", "line_total": 5590}],
        "item_count": 2,
        "total": 5590,
    }"""

    items = await read_items(user_id)
    lines = [{**item, "line_total": item["unit_price"] * item["quantity"]} for item in items]
    return {
        "lines": lines,
        "item_count": sum(line["quantity"] for line in lines),
        "total": sum(line["line_total"] for line in lines),
    }


async def add_to_cart(user_id: str, product_id: int) -> dict:
    """Put one more of a product in the cart. Raises LookupError when there is no such product, and ValueError when
    there are not enough left."""

    product = await load_product(product_id)
    if not product:
        raise LookupError(f"There is no product {product_id}.")

    items = await read_items(user_id)
    item = next((item for item in items if item["product_id"] == product_id), None)
    if (item["quantity"] if item else 0) + 1 > product["stock_quantity"]:
        raise ValueError(f"{product['name']} is sold out." if product["stock_quantity"] == 0 else f"Only {product['stock_quantity']} of {product['name']} left.")

    if item:
        item["quantity"] += 1
    else:
        items.append(
            {
                "product_id": product_id,
                "name": product["name"],
                "brand": product["brand"],
                "unit_price": product["price"],
                "quantity": 1,
                "image_url": product["image_url"],
            }
        )
    await write_items(user_id, items)
    return await get_cart(user_id)


async def remove_from_cart(user_id: str, product_id: int) -> dict:
    """Take a product out of the cart, whatever its quantity, and return the cart."""

    items = await read_items(user_id)
    await write_items(user_id, [item for item in items if item["product_id"] != product_id])
    return await get_cart(user_id)


async def empty_cart(user_id: str) -> None:
    """Remove everything from the shopper's cart."""

    await write_items(user_id, [])
