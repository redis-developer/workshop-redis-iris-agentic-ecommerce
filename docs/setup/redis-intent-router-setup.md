# Set up Redis Intent Router

Create the Intent Router that decides what each message is about, and collect the values for your `.env`. When you are done, go back to the [README](../../README.md#set-environment-variables).

These steps follow [Create an Intent Router](https://redis.io/docs/latest/operate/iris/intent-router/create-router). You need the Redis database from [Set up a Redis database](redis-database-setup.md) first.

## Create the router

In the [Redis Cloud console](https://cloud.redis.io/), choose **Intent Router** under **Iris**, then **New Intent Router**.

| Setting | Value |
|---|---|
| Name | Anything, for example `redis-iris-shop` |
| Database | The database from the previous guide |
| Template | **Custom** |
| Embedding model | The one the console selects |

The database and the embedding model cannot be changed after you create the router. Choose **Create Intent Router**.

## Create an API key and copy the details

In the **Connect to Intent Router** step (or later, with the router's **Connect** button), choose **Create an API key**.

| Setting | Value |
|---|---|
| Key name | Anything, for example `shop-workshop` |
| What can this key do? | `full`. The seed script adds the intents, and the app matches messages against them. |
| Expiration | Your choice (the default is 90 days) |

The console shows the key only once. This is your `IRIS_INTENT_ROUTER_API_KEY`.

Copy the **Endpoint** (`IRIS_INTENT_ROUTER_URL`) and the **Router ID** (`IRIS_INTENT_ROUTER_ID`) from **Connection details**.

## You add no intents by hand

The seed script (`scripts/seed_intents.py`) adds the shop's intents, such as `search_products`, `order_status` and `off_topic`, each with example messages. The console cannot set what an intent leads to, so the script does it through the API. After it runs, you can see the intents on the router's **Intents** tab, and try a message with **Try a query**.
