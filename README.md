# Redis Iris Workshop: Agentic E-commerce

Learn to build context-aware agents that reuse knowledge, scale with demand, and cut production costs

## Table of contents

- [Introduction](#introduction)
- [Set up](#set-up)
- [Set environment variables](#set-environment-variables)
- [Scripts](#scripts)
- [Seed the data](#seed-the-data)
- [Run the application](#run-the-application)
- [Workshop instructions](#workshop-instructions)
- [Resources](#resources)
- [Maintainers](#maintainers)

## Introduction

You will build an AI shopping assistant that remembers each shopper, finds the right products, manages their cart and orders, and answers with the right context. You build it step by step with Redis Iris.

- The assistant runs on [LangGraph](https://langchain-ai.github.io/langgraph/), [FastAPI](https://fastapi.tiangolo.com/) and OpenAI.
- [Redis Agent Memory](https://redis.io/docs/latest/operate/iris/agent-memory/create-service/) remembers the conversation, and what each shopper likes.
- [Redis Context Gateway](https://redis.io/docs/latest/operate/iris/context-gateway/create-gateway) generates the tools that give the assistant the shop's data.
- [Redis Agent Playbooks](https://redis.io/docs/latest/operate/iris/agent-playbook/create-playbook) answers questions about the shop from approved content, and the [Redis Intent Router](https://redis.io/docs/latest/operate/iris/intent-router/create-router) works out what a shopper wants.
- [Redis Lens](https://redis.io/docs/latest/operate/iris/lens/create-lens/) shows every step the assistant takes.
- The shop's products, carts and orders are kept in Redis.

## Set up

Pick **one** of these two ways to run the workshop. Each step below shows the command for each of them where they differ.

**Option 1: Docker** (nothing to install except [Docker](https://docs.docker.com/get-started/get-docker/)): get the code, then follow the steps below. Where a step has a `uv` command, the Docker command is next to it.

**Option 2: Your machine** (needs [uv](https://docs.astral.sh/uv/); it fetches Python 3.15 for you): get the code, then install uv with one of these (see the [installation guide](https://docs.astral.sh/uv/getting-started/installation/)):

- macOS with Homebrew: `brew install uv`
- macOS and Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

Then install the packages once:

```bash
uv sync
```

## Set environment variables

```bash
cp .env.example .env
```

Each step below gives you values for `.env`. You only need real values for steps 1 and 2 to seed the shop. The other values can stay as they are in `.env.example` until you create each service.

### 1. OpenAI API key

Create a key on the [OpenAI API keys page](https://platform.openai.com/api-keys). This is your `OPENAI_API_KEY`.

### 2. Redis database

Follow [Set up a Redis database](docs/setup/redis-database-setup.md). It gives you `REDIS_URL`.

Now [seed the shop](#seed-the-data) (products first, then shoppers). The next steps need those records to exist.

### 3. Redis Agent Memory

Follow [Set up Redis Agent Memory](docs/setup/redis-agent-memory-setup.md). It gives you `IRIS_AGENT_MEMORY_URL`, `IRIS_AGENT_MEMORY_STORE_ID` and `IRIS_AGENT_MEMORY_API_KEY`.

### 4. Redis Agent Playbooks

Follow [Set up Redis Agent Playbooks](docs/setup/redis-agent-playbooks-setup.md). It gives you `IRIS_AGENT_PLAYBOOKS_URL`, `IRIS_AGENT_PLAYBOOKS_PLAYBOOK_ID` and `IRIS_AGENT_PLAYBOOKS_API_KEY`.

### 5. Redis Intent Router

Follow [Set up Redis Intent Router](docs/setup/redis-intent-router-setup.md). It gives you `IRIS_INTENT_ROUTER_URL`, `IRIS_INTENT_ROUTER_ID` and `IRIS_INTENT_ROUTER_API_KEY`.

### 6. Redis Context Gateway

Follow [Set up Redis Context Gateway](docs/setup/redis-context-gateway-setup.md). It gives you `IRIS_CONTEXT_GATEWAY_URL`, `IRIS_CONTEXT_GATEWAY_ID` and `IRIS_CONTEXT_GATEWAY_API_KEY`. Do this after you have seeded the shop.

### 7. Redis Lens

Follow [Set up Redis Lens](docs/setup/redis-lens-setup.md). It gives you `IRIS_LENS_ENDPOINT` and `IRIS_LENS_API_KEY`.

### 8. Check it

```bash
uv run python scripts/check.py
```

With Docker (the first time, this builds the image, which takes a few minutes):

```bash
docker compose run --rm app python scripts/check.py
```

It tests OpenAI, your Redis database and each Iris service, and says what is missing or wrong.

## Scripts

All of them are in the `scripts/` folder, and you run each one with `uv run python scripts/<name>.py`. With Docker, run it as `docker compose run --rm app python scripts/<name>.py`.

| Script | What it does | When to run it |
|---|---|---|
| [`check.py`](scripts/check.py) | Checks that OpenAI, Redis and every Iris service can be reached, and says what is wrong. | After you fill in `.env`, and any time something stops working. |
| [`seed_products.py`](scripts/seed_products.py) | Writes the products to Redis, turns each one into a vector, and creates the product search index. This is the slow one. | Once, first. Again only if the products change. |
| [`seed_shoppers.py`](scripts/seed_shoppers.py) | Writes the shoppers with empty carts, their past orders, and the order search index. | After `seed_products.py`. It is quick, and it is safe to run again to put the shoppers back as they began. |
| [`seed_agent_memory.py`](scripts/seed_agent_memory.py) | Gives each shopper a long-term memory of their preferences (sizes, brands, budget), so the assistant knows them from the first message. | After you have set up Agent Memory and added the `shopper_preference` memory type. |
| [`seed_iris.py`](scripts/seed_iris.py) | Publishes the shop's intents to the Intent Router, and its FAQs and Skills to Agent Playbooks. | After you have set up the Intent Router and Agent Playbooks. |

## Seed the data

Run these in order. Each one prints what it did, and each is safe to run again.

### 1. The products

```bash
uv run python scripts/seed_products.py
```

With Docker:

```bash
docker compose run --rm app python scripts/seed_products.py
```

This reads the dataset in `data/dataset/products` and turns every product into a vector with OpenAI, so it is slow. It needs a real `OPENAI_API_KEY` and `REDIS_URL`.

### 2. The shoppers and their orders

```bash
uv run python scripts/seed_shoppers.py
```

With Docker:

```bash
docker compose run --rm app python scripts/seed_shoppers.py
```

This gives you three shoppers, each with an empty cart and one or two past orders (delivered, shipped or returned). Orders you place in the app stay in Redis when you run it again.

### 3. The shoppers' memories

```bash
uv run python scripts/seed_agent_memory.py
```

With Docker:

```bash
docker compose run --rm app python scripts/seed_agent_memory.py
```

Add `--reset` to delete these shoppers' memories first and add them again. It never touches anyone else's memories.

### 4. The intents, FAQs and Skills

```bash
uv run python scripts/seed_iris.py
```

With Docker:

```bash
docker compose run --rm app python scripts/seed_iris.py
```

You can see what it published in the Intent Router and Agent Playbooks consoles.

## Run the application

### Start the app (with Docker)

```bash
docker compose up --build
```

This also starts JupyterLab, at http://localhost:8888.

### Start the app (with uv, on your machine)

```bash
uv run uvicorn backend.main:app --port 3000 --reload      # restarts when you save a file
```

### Open it

Open http://localhost:3000?user=ashwin to go straight into the shop as a shopper. The name after `user=` is the shopper's ID. Without it, the page asks you to type a name or pick one of the three seeded shoppers, and then adds `?user=` to the address. Use the **Developer mode** switch at the top to see how long each search took, which Redis command it used, and the scores of each product.

## Workshop instructions

You spend your time on the Redis Iris code. The rest of the shop is already written. The assistant you start with has no memory and no Context Gateway tools, and each exercise adds one piece.

To see how the pieces fit together, and which ones each exercise adds, open the [architecture diagram](frontend/architecture.html). With the app running, it is at http://localhost:3000/architecture.html.

### How to work on the files (your choice)

**In your own editor.** Open the files from the tables, edit them and save. The running app only sees what you save, and `--reload` restarts it when you do.

**Or run them as notebooks in JupyterLab (optional).** The exercise files can be run cell by cell, so you can try a step on its own before the app uses it. Register the kernel once (Docker already has it; with Docker, JupyterLab is already running at http://localhost:8888, so skip these two commands), then start JupyterLab:

```bash
uv run python -m ipykernel install --sys-prefix --name workshop-redis-iris-agentic-ecommerce --display-name "Agentic e-commerce with Redis Iris" --env PYTHONPATH "$(pwd)"
uv run jupyter lab
```

Right-click an exercise file and choose **Open With → Notebook**. When it asks for a kernel, choose **Agentic e-commerce with Redis Iris**: it is the one with this project's packages, so a cell that says a module is missing is on another kernel.

### Overview

#### Part 1: Agent memory

| Exercise | What to do | Relevant files |
|---|---|---|
| 1. See what no memory looks like | Run the app and watch it forget | none |
| 2. Session memory | Remember the conversation so far | [`session_memory.py`](backend/modules/ai/agent_memory/session_memory.py), [`index.py`](backend/modules/ai/agent_workflow/index.py), [`prompts.py`](backend/modules/ai/agent_workflow/prompts.py) |
| 3. Save a long-term memory | Let the model save a lasting fact about the shopper | [`long_term_memory.py`](backend/modules/ai/agent_memory/long_term_memory.py), [`memory_tools.py`](backend/modules/ai/agent_workflow/tools/memory_tools.py) |
| 4. Recall memories | Look up what we know about the shopper before the model runs | [`long_term_memory.py`](backend/modules/ai/agent_memory/long_term_memory.py), [`nodes.py`](backend/modules/ai/agent_workflow/nodes.py) |

#### Part 2: Context Gateway

| Exercise | What to do | Relevant files |
|---|---|---|
| 5. Generate tools with the Context Gateway, and expose the approved ones to the agent | Initialize the Context Gateway and view the tools it generates, then approve only the product catalog tools and give them to the agent | [`tools.py`](backend/modules/ai/context_gateway/tools.py), [`print_gateway_tools.py`](scripts/print_gateway_tools.py) |

### Exercises

Where to write: look for `# TODO` in the files.

#### Exercise 1: see what no memory looks like

Nothing to write. Run the app, sign in as `ashwin` and open the assistant. Say "I wear size 9 shoes". Then open the **Memory** tab, press **Start a new conversation**, and ask "what shoe size do I wear?". The assistant has no idea what you mean. Without memory, every conversation starts from nothing.

---

#### Exercise 2: session memory

Make the assistant remember the conversation so far.

1. **Step A.** Add each message to the session in Redis Agent Memory, and read the conversation back.
2. **Step B.** Before each model call, put the conversation so far into the prompt. Ask "which shoes did you just show me?" to try it. Then change how many of the latest messages the model gets, and watch what it forgets.

---

#### Exercise 3: save a long-term memory

Make a lasting fact outlive the conversation.

1. **Step A.** Create a long-term memory with its text, its owner (the shopper), a type and topics.
2. **Step B.** Write the `save_memory` tool and give it to the assistant, by adding it to the `memory_tools` list at the bottom of its file. Say "I wear size M in tops", then open the **Memory** tab.

---

#### Exercise 4: recall memories

Instead of waiting for the model to ask, look up what we know about the shopper before the model runs, so it has their sizes and brands from the first word.

1. **Step A.** Search a shopper's long-term memories by meaning, only their own, with an optional memory type.
2. **Step B.** Write `recall_memories` in `nodes.py`. It searches for what the shopper just said, and for their lasting preferences, at the same time. Sign in as `ashwin`, say "hey" and ask for running shoes, and see that the assistant already knows his sizes and brands. Then try signing in with your own name.

---

#### Exercise 5: generate tools with the Context Gateway, and expose the approved ones to the agent

The Context Gateway builds tools from the shop's data model. You choose which of them the assistant can use.

1. **Step A.** Initialize the Context Gateway and view the tools it generates. Write `print_gateway_tools`, then run it:

   ```bash
   uv run python scripts/print_gateway_tools.py
   ```

   With Docker:

   ```bash
   docker compose run --rm app python scripts/print_gateway_tools.py
   ```
2. **Step B.** Approve only the product catalog tools, and expose them to the agent. Write `fetch_product_catalog_tools`. The app adds what it returns when it starts. Turn on **Developer mode**, ask "how many Nike products are there?", and look for the Context Gateway step.

## Resources

- [Try Redis free](https://redis.io/try-free/?utm_source=devrel&utm_medium=workshop)
- [RedisVL](https://redis.io/docs/latest/develop/ai/redisvl/?utm_source=devrel&utm_medium=workshop)
- [Redis Agent Memory](https://redis.io/docs/latest/operate/iris/agent-memory/create-service/)
- [Redis Context Gateway](https://redis.io/docs/latest/operate/iris/context-gateway/create-gateway)
- [Redis Agent Playbooks](https://redis.io/docs/latest/operate/iris/agent-playbook/create-playbook)
- [Redis Intent Router](https://redis.io/docs/latest/operate/iris/intent-router/create-router)
- [Redis Lens](https://redis.io/docs/latest/operate/iris/lens/create-lens/)

## Maintainers

- **Ashwin Hariharan** - [LinkedIn](https://www.linkedin.com/in/iyerashwinhariharan/)
- **Bhavana Giri** - [LinkedIn](https://www.linkedin.com/in/bhavana-anant-giri-0a43109b/)
