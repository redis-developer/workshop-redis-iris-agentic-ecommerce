"""Every way of searching the products. They all take what the shopper asked for and return the matching rows, best first."""

from redisvl.query import HybridQuery, RangeQuery, TextQuery, VectorQuery
from redisvl.query.filter import FilterExpression, Num, Tag

from backend.lib.redis_client import redis_client
from backend.modules.ai import embed_text
from backend.modules.product.data.product_index import product_index
from backend.modules.product.domain.product_filters import ProductFilters

search_index = product_index(redis_client)

# Everything a product has except its vector, which is large and only the search uses. Every search returns these, so the page can
# show the products it finds without reading them again.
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


def filter_expression(filters: ProductFilters) -> FilterExpression:
    """Turn what the shopper picked in the sidebar into a filter Redis understands.

    Every kind of filter is combined with "and". Within one kind, any of the values will do: brands Nike and Puma mean
    "Nike or Puma", and together with a price up to 3000 that is "(Nike or Puma) and a price of 3000 or less". A kind the
    shopper left empty narrows nothing, and when nothing is picked at all, every product passes.
    """

    return (
        (Tag("gender") == filters.genders)
        & (Tag("category") == filters.categories)
        & (Tag("sub_category") == filters.sub_categories)
        & (Tag("brand") == filters.brands)
        & (Tag("colours") == filters.colours)
        & (Tag("sizes") == filters.sizes)
        & (Tag("usage") == filters.usages)
        & (Tag("season") == filters.seasons)
        & (Num("price") <= filters.maximum_price)
        & (Num("stock_quantity") >= (1 if filters.in_stock_only else None))
    )


async def text_search(filters: ProductFilters) -> list[dict]:
    """Search by the words the shopper typed, like a keyword search.

    A product is found if its name or description contains any of the words of the text. Products are ranked by BM25, a score that
    is higher when more of the words appear in a product, and when those words are rare in the other products. Matching is by the
    words themselves: "jacket" will not find "coat". The filters in the sidebar are ignored.

    Returns up to 100 rows, the best match first.
    """

    text = filters.text.strip()

    query = TextQuery(
        text=text,
        text_field_name="name|description",
        stopwords=None,
        num_results=100,
        return_fields=PRODUCT_PATHS,
    )
    return await search_index.query(query)


async def text_filtered_search(filters: ProductFilters) -> list[dict]:
    """Search by the words the shopper typed, only among the products that pass the sidebar filters.

    This is text_search with the filters applied, so "navy shirt" with the brand Nike picked finds only Nike products that have
    "navy" or "shirt" in them, the ones with both first.

    Returns up to 100 rows, the best match first.
    """

    text = filters.text.strip()

    query = TextQuery(
        text=text,
        text_field_name="name|description",
        stopwords=None,
        filter_expression=filter_expression(filters),
        num_results=100,
        return_fields=PRODUCT_PATHS,
    )
    return await search_index.query(query)


async def vector_search(filters: ProductFilters) -> list[dict]:
    """Search by meaning, not by words.

    The text is turned into a vector (a list of numbers that stands for its meaning), and the products whose vector is closest to
    it come first. A product can be found without sharing any word with the text: "something warm for winter" can find a jacket.
    It always returns the nearest products, even when none of them is a good match. The sidebar filters are ignored.

    Returns 100 rows, the closest first.
    """

    text = filters.text.strip()

    query = VectorQuery(
        vector=await embed_text(text),
        vector_field_name="embedding",
        num_results=100,
        return_fields=PRODUCT_PATHS,
        return_score=True,
    )
    return await search_index.query(query)


async def vector_filtered_search(filters: ProductFilters) -> list[dict]:
    """Search by meaning, only among the products that pass the sidebar filters.

    This is vector_search with the filters applied, so it finds the closest products to the text that are also, for example,
    from the brand Nike and under 3000.

    Returns up to 100 rows, the closest first.
    """

    text = filters.text.strip()

    query = VectorQuery(
        vector=await embed_text(text),
        vector_field_name="embedding",
        filter_expression=filter_expression(filters),
        num_results=100,
        return_fields=PRODUCT_PATHS,
        return_score=True,
    )
    return await search_index.query(query)


async def range_search(filters: ProductFilters) -> list[dict]:
    """Search by meaning, but only return products that are close enough to the text.

    vector_search always returns the nearest products, good or bad. This one returns only the products whose distance from the
    text is at most 0.7 (0 is the same meaning and 2 the opposite). So a clear question gives several products, and a text that
    matches nothing gives none. The sidebar filters apply.

    Returns up to 100 rows, the closest first.
    """

    text = filters.text.strip()

    query = RangeQuery(
        vector=await embed_text(text),
        vector_field_name="embedding",
        filter_expression=filter_expression(filters),
        distance_threshold=0.7,
        num_results=100,
        return_fields=PRODUCT_PATHS,
        return_score=True,
    )
    return await search_index.query(query)


async def hybrid_search(filters: ProductFilters) -> list[dict]:
    """Search by words and by meaning together, which usually gives the best results.

    The words find exact matches, and the meaning finds related products that use other words. Redis runs both searches and merges
    the two lists with rank fusion: a product that ranks high in both lists comes first. The sidebar filters apply to both.

    Each row has the key of the product and three scores: text_score (BM25, from the words), vector_similarity (from the meaning,
    0 to 1, where 0.5 is unrelated) and combined_score (the merged score used for the order).

    Returns up to 100 rows, the best match first.
    """

    text = filters.text.strip()

    query = HybridQuery(
        text=text,
        text_field_name="name|description",
        vector=await embed_text(text),
        vector_field_name="embedding",
        filter_expression=filter_expression(filters),
        vector_search_method="KNN",
        stopwords=None,
        combination_method="RRF",
        rrf_window=100,
        rrf_constant=60,
        yield_text_score_as="text_score",
        yield_vsim_score_as="vector_similarity",
        yield_combined_score_as="combined_score",
        num_results=100,
        return_fields=["__key", *PRODUCT_PATHS],
    )
    return await search_index.query(query)


# The search the shop uses when someone types text. Each exercise points it at the next search.
search = hybrid_search
