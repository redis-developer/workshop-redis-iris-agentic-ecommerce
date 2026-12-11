"""Finding products: by what the shopper typed when there is text, by the filters alone when there is not."""

import time
from dataclasses import dataclass

from backend.modules.product.data.product_reader import list_default_products, load_products, to_hits
from backend.modules.product.data.redis_search import search
from backend.modules.product.domain.product_filters import ProductFilters


# The orders a shopper can choose besides the best match: the field, and which end comes first
SORTS = {"rating": ("rating", "DESC"), "price_low": ("price", "ASC"), "price_high": ("price", "DESC")}
DEFAULT_SORT = "relevance"


@dataclass
class SearchPage:
    total: int
    products: list[dict]
    # Which Redis command ran and how long it took, for the developer panel
    command: str
    duration_milliseconds: float


async def search_products(filters: ProductFilters, sort: str = DEFAULT_SORT, offset: int = 0, limit: int = 24) -> SearchPage:
    """Find the products for one page of the shop.

    With text, it runs the search chosen in redis_search.py (words, meaning, or both together). The best match comes first, unless
    the shopper chose another order. Without text, it lists the products that pass the filters. Products found by a search carry
    their scores. offset is how many products to skip, and limit is how many to return."""

    started = time.perf_counter()
    page_start = offset
    page_end = offset + limit
    scores = {}

    text = filters.text.strip()

    if text:
        if search.__name__.startswith("hybrid"):
            command = "FT.HYBRID"
        else:
            command = "FT.SEARCH"

        rows = await search(filters)
        hits = to_hits(rows)
        total = len(hits)
        for hit in hits:
            scores[hit["key"]] = hit["scores"]

        if sort in SORTS:
            # Another order than the best match: sort everything the search found, then take the page
            field, direction = SORTS[sort]
            keys = [hit["key"] for hit in hits]
            found = await load_products(keys)
            descending = direction == "DESC"
            sorted_products = sorted(found, key=lambda product: product[field], reverse=descending)
            products = sorted_products[page_start:page_end]
        else:
            page_hits = hits[page_start:page_end]
            keys = [hit["key"] for hit in page_hits]
            products = await load_products(keys)
    else:
        command = "FT.SEARCH"
        default_sort = SORTS.get(sort, SORTS["rating"])
        keys, total = await list_default_products(filters, default_sort, offset, limit)
        products = await load_products(keys)

    duration = (time.perf_counter() - started) * 1000

    for product in products:
        key = f"shop:product:{product['product_id']}"
        if key in scores:
            product["scores"] = scores[key]

    return SearchPage(total=total, products=products, command=command, duration_milliseconds=round(duration, 1))
