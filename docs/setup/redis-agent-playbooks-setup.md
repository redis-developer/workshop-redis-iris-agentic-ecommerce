# Set up Redis Agent Playbooks

Create the Agent Playbooks service that holds the shop's approved answers (FAQs) and procedures (Skills), and collect the values for your `.env`. When you are done, go back to the [README](../../README.md#set-environment-variables).

These steps follow [Create a playbook](https://redis.io/docs/latest/operate/iris/agent-playbook/create-playbook). You need the Redis database from [Set up a Redis database](redis-database-setup.md) first.

## Create the playbook

In the [Redis Cloud console](https://cloud.redis.io/), choose **Agent Playbooks** under **Iris**, then **New playbook**.

| Setting | Value |
|---|---|
| Name | Anything, for example `redis-iris-shop` |
| Database | The database from the previous guide |
| Embedding model | One labelled **Redis**, so you need no provider key of your own |

The database and the embedding model cannot be changed after you create the playbook. Choose **Create playbook**: it can take up to two minutes.

## Create an API key and copy the details

On the playbook's page, choose **Connect**, then **Create an API key**.

| Setting | Value |
|---|---|
| Key name | Anything, for example `shop-workshop` |
| What can this key do? | `read`, `write` and `publish`. The seed script publishes the FAQs and Skills, and the app reads them. |
| Expiration | Your choice (the default is 90 days) |

The console shows the key only once. This is your `IRIS_AGENT_PLAYBOOKS_API_KEY`.

Copy the **Endpoint** (`IRIS_AGENT_PLAYBOOKS_URL`) and the **Playbook ID** (`IRIS_AGENT_PLAYBOOKS_PLAYBOOK_ID`) from the **Connect to Playbook** dialog.

## You add no content by hand

The seed scripts `scripts/seed_faqs.py` and `scripts/seed_skills.py` publish the shop's FAQs, such as the returns policy, and its Skills, such as how to compare products. After it runs, you can see them in the console, on the playbook's **Registry** tab.
