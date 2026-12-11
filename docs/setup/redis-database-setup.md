# Set up a Redis database

Create the Redis database that holds the shop (the products, the shoppers with their carts, and the orders), the Agent Mesh streams and the data of the Iris services, and collect `REDIS_URL` for your `.env`. When you are done, go back to the [README](../../README.md#set-environment-variables).

## Create the database

In the [Redis Cloud console](https://cloud.redis.io/), [create a database](https://redis.io/docs/latest/operate/rc/databases/create-database/) with these settings:

| Setting | Value |
|---|---|
| Plan | Essentials or Pro (Redis Flex is not supported by Agent Memory) |
| Redis version | 8.6.2 or later. Agent Mesh writes its streams with idempotent `XADD`, which needs it. |
| Public endpoint | On |
| Default user | Enabled, with a password |
| Capabilities | Redis Query Engine (search and vector search) and JSON |

If the database has a CIDR allow list, the Iris services need to reach it. Add the IP addresses the console lists under **Security** when you create a service.

## Copy the connection details

Copy the **public endpoint** and the **password of the default user** from the database page, and put them together as:

```text
redis://default:<password>@<endpoint>
```

This is your `REDIS_URL`.

## One database is enough

The shop and every Iris service can use this one database. The shop keeps its keys under `shop:`, so they do not mix with the services' own data.

Lens asks for a records database and a content database when you create it. Use this database for both if the console accepts the same one for each, and otherwise create a second database for the content: any Redis Cloud database will do.
