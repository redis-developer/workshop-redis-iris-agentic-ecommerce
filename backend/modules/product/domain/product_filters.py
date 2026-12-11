"""What a shopper can ask for when looking for products."""

from dataclasses import dataclass


@dataclass
class ProductFilters:
    """What narrows the products down. Every list is an 'any of these' within itself, and the lists combine with 'and'.
    A filter that is None is not used. An empty list is not the same: Redis reads it as 'none of these', which matches nothing."""

    text: str = ""
    genders: list[str] | None = None
    categories: list[str] | None = None
    sub_categories: list[str] | None = None
    brands: list[str] | None = None
    colours: list[str] | None = None
    sizes: list[str] | None = None
    usages: list[str] | None = None
    seasons: list[str] | None = None
    maximum_price: int | None = None
    in_stock_only: bool = False
