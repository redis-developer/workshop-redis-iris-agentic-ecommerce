"""
Gives the three shoppers (ashwin, bhavana, prasan) some long-term memories, so the assistant knows them from the first message.
Each name is the name to log in with: the shopper's ID is the name typed on the login screen.
The shoppers are in data/shoppers.json. For each shopper this writes one shopper_preference memory: the interests, sizes,
brands, unwanted things, budget and standing instructions. That is a custom memory type, so add it to your Agent Memory
service first (docs/setup/redis-agent-memory-setup.md).
Safe to run again: each memory has a fixed id, and the service skips ids that already exist, so a second run
does not add copies. It never changes a memory that is already there.

    uv run python scripts/seed_agent_memory.py           # add what is missing
    uv run python scripts/seed_agent_memory.py --reset   # delete ALL of these shoppers' memories first, then add them again

`--reset` deletes every long-term memory of ashwin, bhavana and prasan, including the ones the service made from their
conversations. It does not touch anyone else's memories.
"""

import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from redis_iris.agent_memory import AgentMemory

load_dotenv()

SHOPPERS_FILE = Path(__file__).parent.parent / "data" / "shoppers.json"

# The longest to wait for the service when writing the memories
TIMEOUT_MS = 60_000

shoppers = json.loads(SHOPPERS_FILE.read_text())["shoppers"]

agent_memory = AgentMemory.from_env()


def preference_memory(shopper: dict) -> dict:
    preferences = shopper["preferences"]
    text = (
        f"{shopper['name']} shops in the {shopper['gender']}'s range. "
        f"{shopper['name']} is interested in {' and '.join(preferences['interests'])}. "
        f"Sizes: {', '.join(preferences['sizes'])}. "
        f"Favourite brands: {', '.join(preferences['favourite_brands'])}. "
        f"Does not want to be shown: {', '.join(preferences['unwanted'])}. "
        f"Budget: {preferences['budget']}. "
        f"Standing instructions: {'; '.join(preferences['standing_instructions'])}."
    )
    return {
        "memory_id": f"{shopper['id']}-preferences",
        "owner_id": shopper["id"],
        "memory_type": "shopper_preference",
        "text": text,
        "topics": ["style", "size", "budget"],
        # One value for each field of the shopper_preference memory type, with the same names
        "attributes": preferences,
    }


memories = [preference_memory(shopper) for shopper in shoppers]


async def delete_all_memories(user_id: str) -> int:
    """Delete every long-term memory this shopper owns. Returns how many were deleted."""
    total = 0
    while True:
        # No query: this lists the shopper's memories instead of searching for the closest ones. Ten at a time:
        # the service refuses to delete many in one request, and the loop asks again until none are left.
        found = await agent_memory.client.search_long_term_memory_async(
            request={"limit": 10, "sort_by": "createdAt", "filter_": {"owner_id": {"eq": user_id}, "op": "ALL"}},
            timeout_ms=TIMEOUT_MS,
        )
        if not found.items:
            return total
        removed = await agent_memory.client.bulk_delete_long_term_memories_async(
            memory_ids=[record.memory_id for record in found.items], timeout_ms=TIMEOUT_MS
        )
        for error in removed.errors or []:
            print(f"✗ {error.memory_id}: {error.detail or error.title}")
        if not removed.deleted:
            print(f"✗ Found {len(found.items)} memories of {user_id} but none could be deleted.")
            return total  # stop instead of asking again
        total += len(removed.deleted)


async def main() -> int:
    if "--reset" in sys.argv:
        for shopper in shoppers:
            print(f"Deleted {await delete_all_memories(shopper['id'])} memories of {shopper['id']}.")

    result = await agent_memory.client.bulk_create_long_term_memories_async(memories=memories, timeout_ms=TIMEOUT_MS)
    errors = result.errors or []
    already_there = [error for error in errors if error.status == 409]
    failed = [error for error in errors if error.status != 409]

    user_ids = [shopper["id"] for shopper in shoppers]
    print(f"Created {len(result.created)} memories for {', '.join(user_ids)}. {len(already_there)} were already there.")
    print(f"Log in with one of these names to use them: {', '.join(user_ids)}.")
    for error in failed:
        print(f"✗ {error.memory_id}: {error.detail or error.title}")
    if failed:
        print("If it says the memory type is unknown, add the shopper_preference type to your Agent Memory service: docs/setup/redis-agent-memory-setup.md")
    return 1 if failed else 0


sys.exit(asyncio.run(main()))
