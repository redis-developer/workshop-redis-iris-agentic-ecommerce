"""Reading products for the shop: the records in Redis, what a search returned, and the products to show before anything is typed."""

import asyncio
from pathlib import Path

from redisvl.query import CountQuery, FilterQuery

from backend.config import config
from backend.lib.redis_client import redis_client
from backend.modules.product.data.redis_search import filter_expression, search_index
from backend.modules.product.domain.product_filters import ProductFilters

# Everything a product has except its vector, which is large and only the search uses
PRODUCT_PATHS = [
    "$.product_id",
    "$.name",
    "$.brand",
    "$.gender",
    "$.category",
    "$.sub_category",
    "$.colours",
    "$.sizes",
    "$.usage",
    "$.season",
    "$.price",
    "$.rating",
    "$.stock_quantity",
    "$.image_url",
    "$.description",
    "$.details",
]


def to_product(document: dict) -> dict:
    """A product as the page wants it: field names without the JSON path, and one value for each."""

    return {path.removeprefix("$."): values[0] for path, values in document.items() if values}


async def load_products(keys: list[str]) -> list[dict]:
    """The products stored under these keys, in the same order. A key with no product is left out."""

    documents = await asyncio.gather(*(redis_client.json().get(key, *PRODUCT_PATHS) for key in keys))
    return [to_product(document) for document in documents if document]


async def load_product(product_id: int) -> dict | None:
    """The product, or None when there is no such product."""

    products = await load_products([f"shop:product:{product_id}"])
    return products[0] if products else None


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
    """The key of each product found and its scores, in the order of the rows."""

    hits = []
    for row in rows:
        # A hybrid search returns the key as __key, the other searches as id
        key = row.get("__key") or row["id"]
        hits.append({"key": key, "scores": scores_of(row)})
    return hits


async def list_default_products(filters: ProductFilters, sort: tuple[str, str], offset: int, limit: int) -> tuple[list[str], int]:
    """The keys of one page of the products that pass the filters, ordered by a field and a direction (ASC or DESC), and how many
    pass in all."""

    expression = filter_expression(filters)
    query = FilterQuery(expression, return_fields=["name"], sort_by=sort)
    query.paging(offset, limit)
    rows = await search_index.query(query)
    total = await search_index.query(CountQuery(expression))
    keys = []
    for row in rows:
        keys.append(row["id"])
    return keys, total
