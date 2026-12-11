# Set up Redis Context Gateway

Create the Context Gateway that lets the shopping assistant read the shop's orders and products, and collect the values for your `.env`. When you are done, go back to the [README](../../README.md#set-environment-variables).

These steps follow [Create a Context Gateway](https://redis.io/docs/latest/operate/iris/context-gateway/create-gateway). Do them after you have run the shop seeds (`uv run python scripts/seed_products.py` and then `uv run python scripts/seed_shoppers.py`), so the records the gateway describes exist.

## Create the gateway

In the [Redis Cloud console](https://cloud.redis.io/), choose **Context Gateway** under **Redis Iris**, then **New Gateway**.

| Setting | Value |
|---|---|
| Name | Anything, for example `redis-iris-shop` |
| Description | Lets the shopping assistant read the shop's products, shoppers and orders. |
| Tool exposure | **Full**, so each tool keeps its own name, such as `shop__filter_order` |
| Database | Leave it empty. A gateway database is only for caching and compression, and it would have to be a different database from the shop's. |
| Cache and compression | Off. Without a database they stay off. Caching could serve an old order after it changes, and compression swaps large results for handles and adds tools for paging through them, which the workshop does not need. |

Choose **Create Gateway**.

## Add the shop as a Context Surface

A Context Surface tells the gateway what the records in your database look like, so the assistant can read them through tools. On the gateway's **Upstreams** tab, choose **Create Context Surface**.

| Setting | Value |
|---|---|
| Name | Anything, for example `redis-iris-shop` |
| Namespace | `shop`. The gateway puts it in front of every tool name of this surface, such as `shop__filter_order`, so keep it short. |
| Description | The shop's records: products (name, brand, category, colours, sizes, price in rupees, rating and stock), shoppers with their carts, and orders with their items, events, shipment and return. Use it to find products and to check a shopper's cart and orders. The assistant reads this together with the tools, so say what the data is. |
| Database | The database from [Set up a Redis database](redis-database-setup.md): the one that holds the shop's records. This is the surface's source database, a different setting from the gateway's own database, which stays empty. |

Choose **Next** to reach the **Entities** step, then choose **Import JSON** and pick `backend/modules/ai/context_gateway/context-surface.json` from this repository. It describes the three kinds of record the shop keeps: products, shoppers (whose record also holds their cart) and orders. For each one it gives the Redis key, the fields with what they mean, and which of them can be searched.

The shop writes its records under the keys in that file, which start with `shop:`.

If you cannot find **Import JSON**, choose **Create without a data model** instead, create the surface, and then open its **Configuration** tab and choose **Replace from JSON**, and pick the same file.

The gateway then gives the assistant one `filter_<record>` tool for each kind of record, such as `filter_order`. The database and the data model cannot be changed after you create the surface, except through **Edit data model**.

## Create an API key and copy the details

On the gateway's **Configuration** tab, choose **Create API key**.

| Setting | Value |
|---|---|
| Key name | Anything, for example `shop-workshop` |
| What can this key do? | `use`: the assistant lists and calls tools, and does not manage the gateway |
| Expiration | Your choice |

The console shows the key only once. This is your `IRIS_CONTEXT_GATEWAY_API_KEY`.

On the same tab, copy the **MCP endpoint** (`IRIS_CONTEXT_GATEWAY_URL`) and the **Gateway ID** (`IRIS_CONTEXT_GATEWAY_ID`).
