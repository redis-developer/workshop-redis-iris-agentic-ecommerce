"""The Gateway's tools for the model. The Gateway generates them from the data model in context-surface.json, so there is nothing to
write for them here: we look at the tools, and choose which ones the model may use."""

import logging

from redis_iris.integrations.langgraph import gateway_tools

from backend.modules.ai.context_gateway.client import gateway

logger = logging.getLogger(__name__)


def print_gateway_tools() -> None:
    """Ask the Gateway for all its tools, and print each one's name with the arguments it takes."""

    all_tools = gateway_tools(gateway)

    print(f"The Gateway has {len(all_tools)} tools:")
    for tool in all_tools:
        print(f"\n{tool.name}")
        for argument_name, argument in tool.args.items():
            print(f"  {argument_name}: {argument.get('type', 'any')}")


def fetch_product_catalog_tools() -> list:
    """
    Ask the Gateway for only the tools the model may use: the ones that read the product catalog, which is public.

    - Orders and carts are personal, and the Gateway does not yet limit a caller to their own rows, so the assistant reads those
      with its own tools.
    - The search tool is left out too: its search is by words only, and the assistant has its own, which also searches by meaning.

    If the Gateway cannot be reached, the assistant carries on with its own tools.
    """

    product_catalog_tools = ["shop__filter_product", "shop__get_product_by_id", "shop__summarize_product", "shop__count_product"]

    try:
        tools = gateway_tools(gateway, allow=product_catalog_tools)
    except Exception:
        logger.exception("Could not fetch the product catalog tools from the Context Gateway")
        return []

    # OpenAI does not accept `allOf` at the top of a tool's schema, and shop__count_product has one (a rule about when `field` is
    # needed). We take it out of our copy: the Gateway still checks the rule when the tool is called. Taking it out also hides the
    # rule from the model, which then sends `field` with `count` and is refused. So we tell the model the rule in words.
    for tool in tools:
        tool.args_schema.pop("allOf", None)
        if tool.name == "shop__count_product":
            tool.description += (
                "\n\nRules for the arguments: with function 'count', never send 'field'. To count products for each brand, "
                "category and so on, use function 'count' with 'group_by' set to that name. "
                "With function 'count_distinct', 'field' is required."
            )
    return tools
