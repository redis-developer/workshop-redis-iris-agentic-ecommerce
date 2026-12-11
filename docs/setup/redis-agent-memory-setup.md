# Set up Redis Agent Memory

Create the Redis Agent Memory service the shopping assistant uses, and collect the values for your `.env`. When you are done, go back to the [README](../../README.md#set-environment-variables).

These steps follow [Create an Agent Memory service](https://redis.io/docs/latest/operate/iris/agent-memory/create-service/). You need the Redis database from [Set up a Redis database](redis-database-setup.md) first.

## Create the service

In the [Redis Cloud console](https://cloud.redis.io/), choose **Agent Memory** under **Iris**, then **Create Agent Memory service** and **Customize settings**. Enter a name, pick the database and its `default` user, and use these settings:

| Setting | Value |
|---|---|
| Short-term TTL | 1 day |
| Long-term TTL | 365 days |
| Extraction cadence | 60 seconds, so a saved preference shows up quickly in the Memory tab |
| Automatic summarization | On, after 6 messages, keeping the most recent 2 |
| AI model and credentials | Use Redis in-built keys |

## Add the memory types

The shop adds one custom memory type, for what a shopper likes. Open **Memory types & extraction** and add it. A type's name, description and fields cannot be changed once the type is created, so copy them exactly. Its extraction prompt can be edited later.

### `shopper_preference`

What the shopper likes: one profile, with a list for each kind of preference.

| Setting | Value |
|---|---|
| Description | Lasting shopping preferences and standing instructions for a shopper |
| Extraction prompt | Extract a shopper preference only when the shopper explicitly states something stable about themselves: an interest, a size, a favourite brand, something they do not want to be shown, their budget, or a standing instruction. Record a standing instruction only when the shopper says it applies every time, and write it as a short rule the assistant can follow, such as "only show women's ranges". Ignore transient task details, which belong to the current session only: what they are searching for or about to buy, the occasion they are shopping for, a price limit for one search, and what is in their cart or their orders. Do not infer a preference from what the shopper only asked about. Do keep what they say they liked or disliked about something they bought or tried: a brand, fit, material or feature they liked is an interest or a favourite brand, and what they did not like goes under unwanted. |

| Field | Type | Description |
|---|---|---|
| `interests` | `list[str]` | Interests from this list: casual, formal, sports, streetwear, ethnic, outdoor |
| `sizes` | `list[str]` | Sizes the shopper has stated, such as "tops M", "bottoms 32" or "shoes 9" |
| `favourite_brands` | `list[str]` | Brands the shopper likes |
| `unwanted` | `list[str]` | Anything the shopper does not want to be shown: a colour, material, fit, pattern or brand, such as "yellow", "polyester" or "oversized" |
| `budget` | `str` | One of low, mid or high |
| `standing_instructions` | `list[str]` | Rules to apply every time, such as "only show women's ranges" or "avoid anything that needs dry cleaning" |

### Leave built-in extraction on

Agent Memory also extracts its own built-in `semantic` and `episodic` memories from every conversation. Leave that on: it keeps facts your type has no field for, such as the shopper's name, and things that happened.

Next to your custom type it can record the same fact twice, once as `shopper_preference` and once as a built-in `semantic` memory, and both copies come back when the assistant recalls. If you see that in the Memory tab, you can turn off the built-in extraction in this section, so only your type is extracted. Then facts without a field in your type are no longer kept.

## Exclusions: sensitive data and transient details

Turn on **Semantic exclusions**, with this exclusion prompt. It keeps card numbers and passwords out of long-term memory, and it keeps what a shopper only asks for in the moment (a search, a cart, an order they are asking about) in the session, where it belongs:

```text
Do not keep payment card numbers, CVV codes, one-time login codes, passwords, or full street addresses in long-term memory. Do not keep what the assistant said or suggested, or facts about a product such as its price, its stock or its delivery date. Ignore transient task details, which belong to the current session only and must not become long-term memories: a product they are looking for or about to buy ("show me black running shoes", "I'll take the Nike ones"), what is in their cart, an order they are placing or asking about ("where is my order?"), the occasion they are shopping for ("an outfit for a party on Saturday"), a price limit for one search ("under 3000"), and requests to search, compare or recommend. Do not infer a preference from what the shopper only asked about. Keep only what the shopper states about themselves: lasting preferences, things they say they bought or returned, and what they say they liked or disliked about them.
```

This is advisory: it steers what the service extracts, and does not guarantee it.

## Create an API key and copy the details

**Create an API key.** In the create flow (or later, from **Access & Identity** under **Iris**), choose **Create an API key**, give it a name, and allow it to read and write this service. The console shows the key only once. This is your `IRIS_AGENT_MEMORY_API_KEY`.

**Copy the connection details.** On the service's **Configuration** tab, copy the **URL** (`IRIS_AGENT_MEMORY_URL`) and the **Store ID** (`IRIS_AGENT_MEMORY_STORE_ID`).

## Give the shoppers their memories

```bash
uv run python scripts/seed_agent_memory.py
```

It writes one `shopper_preference` memory for each of ashwin, bhavana and prasan, from `data/shoppers.json`. Run it again whenever you want: it skips what is already there, and `--reset` deletes the three shoppers' memories first.

You can see them in the console, or with the command line tool that comes with the `redis-iris` package:

```bash
uv run iris agent-memory memories search "running shoes" --owner ashwin --limit 5
```
