"""
Fills the shop's products, with their search index. This is the slow one, because it turns every product into a vector, so
run it once and not again unless the products change.

  - The products come from the dataset in data/dataset/products: a folder for each product, with its record
    (product-data.json.gz) and its photo (product-img.webp). The dataset has no rating, stock level or sizes, so this
    adds them. They come from the product's id, so a second run gives the same values.

Safe to run again: it writes the same records to the same keys, and rebuilds the search index.

    uv run python scripts/seed_products.py

On a small database, such as the 30 MB free plan, load only some of the products, and never more than 400. This loads 370. The shoppers' past orders
always keep their products, and the others are spread evenly over the dataset, so every kind of product is still there:

    uv run python scripts/seed_products.py --limit 370
"""

import argparse
import asyncio
import gzip
import hashlib
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # so this file can import `backend` when it is run directly

from redis.asyncio import Redis
from redisvl.utils.vectorize import OpenAITextVectorizer

from backend.config import config
from backend.modules.product.data.product_index import create_product_index, product_index

DATASET_DIRECTORY = Path(__file__).parent.parent / "data" / "dataset" / "products"
SHOPPERS_FILE = Path(__file__).parent.parent / "data" / "shoppers.json"

# How many products are sent to OpenAI to be turned into vectors in one request
EMBEDDING_BATCH_SIZE = 100

# The dataset has two products that are not merchandise: free gifts
NOT_FOR_SALE_CATEGORY = "Free Items"

SIZES_BY_SUB_CATEGORY = {
    "Topwear": ["XS", "S", "M", "L", "XL"],
    "Dress": ["XS", "S", "M", "L", "XL"],
    "Innerwear": ["S", "M", "L", "XL"],
    "Bottomwear": ["28", "30", "32", "34", "36"],
    "Shoes": ["6", "7", "8", "9", "10", "11"],
    "Sandal": ["6", "7", "8", "9", "10", "11"],
    "Flip Flops": ["6", "7", "8", "9", "10", "11"],
}
# Watches, bags, belts, ties, scarves and headwear do not come in sizes
ONE_SIZE = ["One size"]

# The dataset writes a description in sections, each starting with a bold heading: <strong>Composition:</strong> Cotton ...
HEADING = re.compile(r"(?i)<strong>\s*([^<]+?)\s*:?\s*</strong>")


def plain_text(markup: str) -> str:
    """The text of some HTML, without the tags and with single spaces."""

    without_tags = re.sub(r"<[^>]+>", " ", markup)
    return " ".join(html.unescape(without_tags).split())


def description_sections(markup: str) -> list[dict]:
    """The sections of a description that have something in them, in order, as text. The text before the first heading has an
    empty heading. For example: [{"heading": "Composition", "text": "Cotton"}, {"heading": "Wash care", "text": "Machine wash"}]"""

    parts = HEADING.split(markup)
    sections = [{"heading": "", "text": plain_text(parts[0])}]
    for index in range(1, len(parts), 2):
        sections.append({"heading": parts[index], "text": plain_text(parts[index + 1])})
    return [section for section in sections if section["text"]]


def description_text(sections: list[dict]) -> str:
    """All the sections as one text, for searching and for the meaning of the product."""

    parts = []
    for section in sections:
        if section["heading"]:
            parts.append(f"{section['heading']}: {section['text']}")
        else:
            parts.append(section["text"])
    return " ".join(parts)


def product_from_dataset(raw: dict) -> dict:
    """One dataset record, in the fields the shop uses."""

    product_id = int(raw["productId"])
    details = description_sections(raw.get("productDescriptors_description_value") or "")
    return {
        "product_id": product_id,
        "name": raw["productDisplayName"],
        "brand": raw["brandName"],
        "gender": raw["gender"],
        "category": raw["masterCategory_typeName"],
        "sub_category": raw["subCategory_typeName"],
        # The dataset writes "Black,NA" when it has no second colour
        "colours": [colour.strip() for colour in raw["productColors"].split(",") if colour.strip() not in ("", "NA")],
        "usage": raw["usage"],
        "season": raw["season"],
        "price": raw["price"],
        "description": description_text(details),
        "details": details,
        "image_url": f"/images/{product_id}.webp",
    }


def read_dataset() -> list[dict]:
    if not DATASET_DIRECTORY.exists():
        raise SystemExit(f"✗ The dataset is missing: expected the product folders in {DATASET_DIRECTORY}")
    products = []
    for folder in sorted(DATASET_DIRECTORY.iterdir()):
        record_file = folder / "product-data.json.gz"
        if not record_file.exists():
            continue
        raw = json.loads(gzip.decompress(record_file.read_bytes()))
        if raw["masterCategory_typeName"] != NOT_FOR_SALE_CATEGORY:
            products.append(product_from_dataset(raw))
    return products


def products_the_orders_need() -> set[int]:
    """The shoppers' past orders are of some products. Those products must always be in the shop."""

    shoppers = json.loads(SHOPPERS_FILE.read_text())["shoppers"]
    product_ids = set()
    for shopper in shoppers:
        for past_order in shopper["past_orders"]:
            product_ids.add(past_order["product_id"])
    return product_ids


def pick_products(products: list[dict], limit: int | None) -> list[dict]:
    """
    All the products, or only `limit` of them. The products the past orders need are always kept. The rest are spread evenly over
    the dataset, so a smaller shop still has every kind of product.
    """

    if limit is None or limit >= len(products):
        return products

    needed_ids = products_the_orders_need()
    chosen = [product for product in products if product["product_id"] in needed_ids]
    others = [product for product in products if product["product_id"] not in needed_ids]

    room_left = max(limit - len(chosen), 0)
    step = len(others) / room_left if room_left else 0
    for position in range(room_left):
        chosen.append(others[int(position * step)])
    return chosen


def unit_hash(product_id: int, salt: str) -> int:
    """A number that depends only on the product and the salt, so the same product always gets the same value."""

    return int(hashlib.sha256(f"{salt}:{product_id}".encode()).hexdigest(), 16)


def product_document(product: dict) -> dict:
    """The record for one product: what the dataset has, plus a rating, a stock level and its sizes."""

    product_id = product["product_id"]
    sold_out = unit_hash(product_id, "sold-out") % 10 == 0
    return {
        **product,
        "sizes": SIZES_BY_SUB_CATEGORY.get(product["sub_category"], ONE_SIZE),
        "rating": round(3.0 + unit_hash(product_id, "rating") % 19 / 10, 1),
        "stock_quantity": 0 if sold_out else 3 + unit_hash(product_id, "stock") % 38,
    }


def embedding_text(product: dict) -> str:
    """What the meaning of a product is made from."""

    return (
        f"{product['name']}. {product['brand']}. {product['category']}, {product['sub_category']} for {product['gender']}. "
        f"{product['usage']}. Colours: {', '.join(product['colours'])}. {product['description']}"
    )


async def main() -> int:
    parser = argparse.ArgumentParser(description="Fill the shop's products and their search index.")
    parser.add_argument("--limit", type=int, help="load only this many products, for a small database such as the 30 MB free plan")
    arguments = parser.parse_args()

    products = pick_products(read_dataset(), arguments.limit)

    redis = Redis.from_url(config.redis_url)
    try:
        documents = [product_document(product) for product in products]

        # RedisVL turns each product's text into a vector, with OpenAI, a batch of products at a time
        print(f"Turning {len(documents)} products into vectors...")
        vectorizer = OpenAITextVectorizer(model=config.embedding_model, api_config={"api_key": config.openai_api_key})
        vectors = await vectorizer.aembed_many(
            [embedding_text(document) for document in documents],
            batch_size=EMBEDDING_BATCH_SIZE,
            dimensions=config.embedding_dimensions,
        )
        for document, vector in zip(documents, vectors):
            document["embedding"] = vector

        index = product_index(redis)

        # Remove products an earlier seed left behind that are not in the dataset now
        new_keys = {index.key(document["product_id"]) for document in documents}
        old_keys = [key async for key in redis.scan_iter(match="shop:product:*") if key.decode() not in new_keys]
        if old_keys:
            await redis.delete(*old_keys)
            print(f"Removed {len(old_keys)} products from an earlier seed.")

        # RedisVL creates the search index, and then writes the products. It makes each key from the index's prefix and the
        # product's id: shop:product:<product_id>. The index picks up each product as it is written.
        await create_product_index(redis)
        await index.load(documents, id_field="product_id")
        print(f"Wrote {len(documents)} products and their search index.")
        print("Next: scripts/seed_shoppers.py, for the shoppers and their orders.")
        return 0
    finally:
        await redis.aclose()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
