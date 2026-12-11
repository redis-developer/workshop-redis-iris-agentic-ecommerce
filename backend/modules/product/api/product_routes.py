from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from backend.modules.product.data.product_reader import load_product, photo_path
from backend.modules.product.domain.filter_options import load_filter_options
from backend.modules.product.domain.product_filters import ProductFilters
from backend.modules.product.domain.product_search import DEFAULT_SORT, search_products

router = APIRouter()

ONE_DAY_IN_SECONDS = 24 * 3600


@router.get("/api/products")
async def products(
    q: str = "",
    gender: Annotated[list[str] | None, Query()] = None,
    category: Annotated[list[str] | None, Query()] = None,
    sub_category: Annotated[list[str] | None, Query()] = None,
    brand: Annotated[list[str] | None, Query()] = None,
    colour: Annotated[list[str] | None, Query()] = None,
    size: Annotated[list[str] | None, Query()] = None,
    usage: Annotated[list[str] | None, Query()] = None,
    season: Annotated[list[str] | None, Query()] = None,
    max_price: int | None = None,
    in_stock: bool = False,
    sort: str = DEFAULT_SORT,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=60)] = 24,
) -> dict:
    """Search the products and return one page of them. With text in q, the products that match it come first. Without text, the
    products that pass the filters are listed. Each filter can be given more than once: brand=Nike&brand=Puma means Nike or Puma.

    page and page_size choose which products come back. sort is relevance (the best match), rating, price_low or price_high."""

    filters = ProductFilters(
        text=q,
        genders=gender,
        categories=category,
        sub_categories=sub_category,
        brands=brand,
        colours=colour,
        sizes=size,
        usages=usage,
        seasons=season,
        maximum_price=max_price,
        in_stock_only=in_stock,
    )
    result = await search_products(filters, sort=sort, offset=(page - 1) * page_size, limit=page_size)
    return {
        "total": result.total,
        "page": page,
        "page_size": page_size,
        "products": result.products,
        "command": result.command,
        "duration_milliseconds": result.duration_milliseconds,
    }


# This comes before /api/products/{product_id}: otherwise "filter-options" would be taken for a product id
@router.get("/api/products/filter-options")
async def filter_options() -> dict:
    """The choices the sidebar offers for each filter, and the lowest and highest price."""

    return await load_filter_options()


@router.get("/api/products/{product_id}")
async def product(product_id: int) -> dict:
    """One product, with its full description. Answers 404 when there is no such product."""

    found = await load_product(product_id)
    if not found:
        raise HTTPException(status_code=404, detail=f"There is no product {product_id}.")
    return found


@router.get("/images/{product_id}.webp")
async def product_photo(product_id: int) -> FileResponse:
    """The photo of a product, from the dataset folder. Answers 404 when the product has no photo."""

    photo = photo_path(product_id)
    if not photo.exists():
        raise HTTPException(status_code=404, detail="There is no photo for this product.")
    return FileResponse(photo, media_type="image/webp", headers={"Cache-Control": f"public, max-age={ONE_DAY_IN_SECONDS}"})
