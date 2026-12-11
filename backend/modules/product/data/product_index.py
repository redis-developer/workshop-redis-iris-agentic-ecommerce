"""The search index over the products: words, filters and meaning in one place."""

from redis.asyncio import Redis
from redisvl.index import AsyncSearchIndex
from redisvl.schema import IndexSchema

from backend.config import config

PRODUCT_SCHEMA = IndexSchema.from_dict(
    {
        "index": {"name": "shop:idx:products", "prefix": "shop:product:", "storage_type": "json"},
        "fields": [
            # Words: the name counts more than the description
            {"name": "name", "type": "text", "path": "$.name", "attrs": {"weight": 5.0}},
            {"name": "description", "type": "text", "path": "$.description"},
            # Filters: exact values, such as a brand or a size
            {"name": "brand", "type": "tag", "path": "$.brand"},
            {"name": "gender", "type": "tag", "path": "$.gender"},
            {"name": "category", "type": "tag", "path": "$.category"},
            {"name": "sub_category", "type": "tag", "path": "$.sub_category"},
            {"name": "colours", "type": "tag", "path": "$.colours[*]"},
            {"name": "sizes", "type": "tag", "path": "$.sizes[*]"},
            {"name": "usage", "type": "tag", "path": "$.usage"},
            {"name": "season", "type": "tag", "path": "$.season"},
            # Ranges
            {"name": "price", "type": "numeric", "path": "$.price", "attrs": {"sortable": True}},
            {"name": "rating", "type": "numeric", "path": "$.rating", "attrs": {"sortable": True}},
            {"name": "stock_quantity", "type": "numeric", "path": "$.stock_quantity", "attrs": {"sortable": True}},
            # Meaning: the vector of the name and description
            {
                "name": "embedding",
                "type": "vector",
                "path": "$.embedding",
                "attrs": {"algorithm": "hnsw", "datatype": "float32", "dims": config.embedding_dimensions, "distance_metric": "cosine"},
            },
        ],
    }
)


def product_index(redis: Redis) -> AsyncSearchIndex:
    """The search index over the products, ready to run queries with."""

    return AsyncSearchIndex(PRODUCT_SCHEMA, redis_client=redis)


async def create_product_index(redis: Redis) -> None:
    """Create the search index over the products in Redis. If an index with the same name exists, it is replaced. The product
    records themselves are not touched: the index only reads them."""

    await product_index(redis).create(overwrite=True, drop=False)
