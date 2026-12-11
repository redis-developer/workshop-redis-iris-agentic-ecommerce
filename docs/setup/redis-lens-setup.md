# Set up Redis Lens

Create the Lens instance that records one trace for each turn of the shopping assistant, and collect the values for your `.env`. When you are done, go back to the [README](../../README.md#set-environment-variables).

These steps follow [Create a Lens instance](https://redis.io/docs/latest/operate/iris/lens/create-lens/). Lens is in beta.

## Create Lens

Each Redis Cloud account has one Lens instance. In the [Redis Cloud console](https://cloud.redis.io/), choose **Lens** under **Iris**, then **New lens**.

| Setting | Value |
|---|---|
| Records database | The database from [Set up a Redis database](redis-database-setup.md). It must be an Essentials or Pro database. |
| Content database | Any Redis Cloud database. It holds the captured prompts, responses and tool payloads. |

You cannot change either database later. Choose **Create**.

## Create an API key and copy the details

The **Lens is ready** dialog shows the connection details. Choose **Create API key**: the **ingest** scope is already selected. Give it a name (letters, numbers, periods, underscores and hyphens), and choose **Create key**. The console shows the key only once. This is your `IRIS_LENS_API_KEY`.

Copy the **Endpoint** from the same dialog. This is your `IRIS_LENS_ENDPOINT`.

## The agent name

`IRIS_LENS_AGENT_ID` is a name you choose. The shopping assistant's traces appear under it in Lens, and the order notifier's traces appear under its own name. The default in `.env.example` is fine.

## See a trace

Once you have sent a message to the assistant, open **Lens** in the console, select the agent, then the session, and expand the turn to see every step.
