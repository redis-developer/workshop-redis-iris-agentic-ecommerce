"""Where what we know about a shopper is kept.

Long-term memory in Redis Agent Memory. Every entry has an owner (`owner_id`), and a search can say whose entries it may look in."""

from typing import Literal, TypedDict
from uuid import uuid4

from redis_iris.agent_memory import models

from backend.modules.ai.agent_memory.client import agent_memory

# What kind of thing an entry is:
#   - semantic: a lasting fact or preference ("wears size M in tops", "likes navy");
#   - episodic: something that happened ("returned a shirt because it was too small");
#   - shopper_preference: the shopper's profile, which the service fills in from what they say (see docs/setup/redis-agent-memory-setup.md).
MemoryType = Literal["semantic", "episodic", "shopper_preference"]


class ProfileEntry(TypedDict):
    # The keys are the JSON the page reads, which is why `memoryType` is in camelCase.
    id: str
    text: str
    memoryType: MemoryType
    topics: list[str]


# How many entries a search returns when it is not told
ENTRIES_PER_SEARCH = 5


async def create_long_term_memory(*, user_id: str, text: str, memory_type: MemoryType, topics: list[str] | None = None) -> models.BulkCreateLongTermMemoriesResponseContent:
    """Add one entry to a shopper's profile. Returns what Agent Memory answered: the ids it created, and any errors."""

    memory = {"memory_id": str(uuid4()), "text": text, "owner_id": user_id, "memory_type": memory_type}
    if topics:
        memory["topics"] = topics
    return await agent_memory.client.bulk_create_long_term_memories_async(memories=[memory])


async def search_long_term_memory(*, query: str, user_id: str, memory_type: MemoryType | None = None, limit: int = ENTRIES_PER_SEARCH) -> list[ProfileEntry]:
    """
    Search a shopper's long-term memories by meaning. With a `memory_type` it only looks at that type.
    It returns the closest entries, at most `limit`.
    """

    types = []
    if memory_type:
        types.append(memory_type)

    recall = await agent_memory.arecall(query, owner=user_id, types=types, limit=limit)

    entries = []
    for memory in recall.memories:
        entries.append({"id": memory.id, "text": memory.text, "memoryType": memory.memory_type or "semantic", "topics": list(memory.topics)})
    return entries


async def find_long_term_memories_by_user_id(user_id: str) -> list[ProfileEntry]:
    """A shopper's entries, for display. A search, so it returns the closest ones rather than every one."""

    return await search_long_term_memory(user_id=user_id, query="what the shopper likes and wants", limit=50)
