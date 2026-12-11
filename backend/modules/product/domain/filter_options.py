"""The values a shopper can filter by, with how many products have each."""

from collections import Counter

from backend.modules.product.data.product_reader import read_values

FILTER_GROUPS = ["gender", "category", "sub_category", "brand", "colours", "sizes", "usage", "season"]
SIZE_ORDER = ["XS", "S", "M", "L", "XL"]


def size_position(size: str) -> tuple[int, int, str]:
    """Where a size goes in the list, as a sort key. Sizes in the order a shopper expects: XS to XL, then numbers from small to
    large, then anything else such as 'One size'. The first number picks the kind (0, 1 or 2) and the second the place within it,
    so ("M" -> (0, 2, "M")) comes before ("9" -> (1, 9, "9")), which comes before ("One size" -> (2, 0, "One size"))."""

    if size in SIZE_ORDER:
        return (0, SIZE_ORDER.index(size), size)
    if size.isdigit():
        return (1, int(size), size)
    return (2, 0, size)


# The filter options are the same for every shopper and change only when the products do, so they are worked out once.
_filter_options: dict | None = None


async def load_filter_options() -> dict:
    """Everything the sidebar needs to build its filters: each value a filter can take, and the lowest and highest price.

    {
        "brand": [{"value": "Nike", "count": 84}, {"value": "Puma", "count": 51}, ...],
        "sizes": [{"value": "S", "count": 120}, {"value": "M", "count": 310}, ...],
        "colours": [...],
        ... one list for each name in FILTER_GROUPS ...
        "price": {"minimum": 199, "maximum": 14999},
    }
    """

    global _filter_options
    if _filter_options is not None:
        return _filter_options

    values_by_field = await read_values([*FILTER_GROUPS, "price"])

    filter_options: dict = {}
    for field_name in FILTER_GROUPS:
        counts: Counter = Counter()
        for value in values_by_field[field_name]:
            if value is None:
                continue  # this product has no value for the field
            # A product has one value, or for colours and sizes, a list of them
            if isinstance(value, list):
                items = value
            else:
                items = [value]
            for item in items:
                counts[item] += 1

        # The values of this filter in the order the sidebar lists them: A to Z, except sizes, which go XS to XL
        if field_name == "sizes":
            ordered_values = sorted(counts, key=size_position)
        else:
            ordered_values = sorted(counts)

        # For example for brand: [{"value": "Nike", "count": 84}, {"value": "Puma", "count": 51}]
        options = []
        for value in ordered_values:
            options.append({"value": value, "count": counts[value]})
        filter_options[field_name] = options

    # Price is not a list of choices: the sidebar only needs the two ends of the slider
    prices = []
    for price in values_by_field["price"]:
        if price is not None:
            prices.append(price)
    if prices:
        filter_options["price"] = {"minimum": min(prices), "maximum": max(prices)}
    else:
        filter_options["price"] = {"minimum": 0, "maximum": 0}
    _filter_options = filter_options
    return filter_options
