"""Reading products for the shop: the records in Redis, what a search returned, and the products to show before anything is typed."""

import json
from pathlib import Path

from redisvl.query import CountQuery, FilterQuery

from backend.config import config
from backend.lib.redis_client import redis_client
from backend.modules.product.data.redis_search import PRODUCT_PATHS, filter_expression, search_index
from backend.modules.product.domain.product_filters import ProductFilters

# The fields a search returns as JSON text. The others are plain text.
JSON_FIELDS = {"product_id", "colours", "sizes", "price", "rating", "stock_quantity", "details"}


def to_product(document: dict) -> dict:
    """A product as the page wants it: field names without the JSON path, and one value for each."""

    return {path.removeprefix("$."): values[0] for path, values in document.items() if values}


def product_from_row(row: dict) -> dict:
    """A product as the page wants it, from a row a search returned. The search returns every value as text, so the numbers and the
    lists are read from their JSON."""

    product = {}
    for path in PRODUCT_PATHS:
        value = row.get(path)
        if value is None:
            continue
        name = path.removeprefix("$.")
        product[name] = json.loads(value) if name in JSON_FIELDS else value
    return product


async def load_product(product_id: int) -> dict | None:
    """One product, read from its record, or None when there is no such product. Used for a single product: its page, and the cart."""

    document = await redis_client.json().get(f"shop:product:{product_id}", *PRODUCT_PATHS)
    if not document:
        return None
    return to_product(document)


def photo_path(product_id: int) -> Path:
    """Where the photo of a product is, in the dataset folder."""

    return config.dataset_directory / "products" / str(product_id) / "product-img.webp"


async def read_values(field_names: list[str]) -> dict[str, list]:
    """For each field, what every product has in it: a value, a list of values, or nothing."""

    keys = []
    async for key in redis_client.scan_iter(match="shop:product:*"):
        keys.append(key)

    values_by_field = {}
    for field_name in field_names:
        # One answer per product: a list holding its value, or None when it has no such field
        answers = await redis_client.json().mget(keys, f"$.{field_name}")

        values = []
        for answer in answers:
            if answer:
                values.append(answer[0])
            else:
                values.append(None)
        values_by_field[field_name] = values
    return values_by_field


def scores_of(row: dict) -> dict:
    """The scores a row has, under one name for each kind: BM25, the likeness of meaning from 0 to 1 (0.5 is unrelated), and
    the score of the merge."""

    scores = {}
    if "text_score" in row:
        scores["text_score"] = float(row["text_score"])
    elif "score" in row:
        scores["text_score"] = float(row["score"])
    if "vector_similarity" in row:
        scores["vector_similarity"] = float(row["vector_similarity"])
    elif "vector_distance" in row:
        scores["vector_similarity"] = 1 - float(row["vector_distance"]) / 2  # a cosine distance runs from 0 to 2
    if "combined_score" in row:
        scores["combined_score"] = float(row["combined_score"])

    rounded_scores = {}
    for name, value in scores.items():
        rounded_scores[name] = round(value, 4)
    return rounded_scores


def to_hits(rows: list[dict]) -> list[dict]:
    """Each product a search found, with its key and its scores, in the order of the rows."""

    hits = []
    for row in rows:
        # A hybrid search returns the key as __key, the other searches as id
        key = row.get("__key") or row["id"]
        hits.append({"key": key, "scores": scores_of(row), "product": product_from_row(row)})
    return hits


async def list_default_products(filters: ProductFilters, sort: tuple[str, str], offset: int, limit: int) -> tuple[list[dict], int]:
    """One page of the products that pass the filters, ordered by a field and a direction (ASC or DESC), and how many pass in all."""

    expression = filter_expression(filters)
    query = FilterQuery(expression, return_fields=PRODUCT_PATHS, sort_by=sort)
    query.paging(offset, limit)
    rows = await search_index.query(query)
    total = await search_index.query(CountQuery(expression))
    products = []
    for row in rows:
        products.append(product_from_row(row))
    return products, total
