# %% [markdown]
# # Where what we know about a shopper is kept
#
# Long-term memory in Redis Agent Memory. Every entry has an owner (`owner_id`), and a search can say whose entries it may look in.
#
# - **Exercise 3A:** create a long-term memory.
# - **Exercise 4A:** search long-term memory.
#
# Step B of 3 is in `ai/agent_workflow/tools/memory_tools.py`, and step B of 4 is in `ai/agent_workflow/nodes.py`.


# %%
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


# %% [markdown]
# ## Exercise 3A: create a long-term memory
#
# **What to do:** create one long-term memory with `agent_memory.client.bulk_create_long_term_memories_async`.
#
# - Every entry has an owner (the shopper), a type and topics, and a new id of your own.


# %%
async def create_long_term_memory(*, user_id: str, text: str, memory_type: MemoryType, topics: list[str] | None = None) -> models.BulkCreateLongTermMemoriesResponseContent:
    """Add one entry to a shopper's profile. Returns what Agent Memory answered: the ids it created, and any errors."""

    # TODO start (Exercise 3A): create the entry with `agent_memory.client.bulk_create_long_term_memories_async(memories=[{...}])`.
    # Each memory has a `memory_id` (a new uuid), its `text`, the `owner_id`, the `memory_type`, and `topics` if there are any.
    # Return what the service answered. Until you write this, the assistant cannot save anything.

    raise NotImplementedError("Exercise 3A: create a long-term memory")

    # TODO end (Exercise 3A)


# %% [markdown]
# <details>
# <summary>Show solution</summary>
#
# ```python
# async def create_long_term_memory(*, user_id: str, text: str, memory_type: MemoryType, topics: list[str] | None = None) -> models.BulkCreateLongTermMemoriesResponseContent:
#     """Add one entry to a shopper's profile. Returns what Agent Memory answered: the ids it created, and any errors."""
#
#     memory = {"memory_id": str(uuid4()), "text": text, "owner_id": user_id, "memory_type": memory_type}
#     if topics:
#         memory["topics"] = topics
#     return await agent_memory.client.bulk_create_long_term_memories_async(memories=[memory])
# ```
#
# </details>


# %% [markdown]
# ## Exercise 4A: search long-term memory
#
# **What to do:** search the shopper's memories with `agent_memory.arecall`, and return them as entries.
#
# Entries are found by meaning, not by keyword. The search only looks in that shopper's entries. With a `memory_type` it only
# looks at that type of entry.
#
# - `await agent_memory.arecall(query, owner=user_id, types=[...], limit=...)` returns a `Recall`. Leave `types` empty to look at every type.
# - Each item of `recall.memories` has `id`, `text`, `memory_type` and `topics`.


# %%
async def search_long_term_memory(*, query: str, user_id: str, memory_type: MemoryType | None = None, limit: int = ENTRIES_PER_SEARCH) -> list[ProfileEntry]:
    """
    Search a shopper's long-term memories by meaning. With a `memory_type` it only looks at that type.
    It returns the closest entries, at most `limit`.
    """

    # TODO start (Exercise 4A): search with `await agent_memory.arecall(query, owner=user_id, types=[...], limit=limit)`.
    # Return the entries as a list of ProfileEntry (see the top of this file).
    # Until you write this, the assistant finds nothing.

    return []

    # TODO end (Exercise 4A)


# %% [markdown]
# <details>
# <summary>Show solution</summary>
#
# ```python
# async def search_long_term_memory(*, query: str, user_id: str, memory_type: MemoryType | None = None, limit: int = ENTRIES_PER_SEARCH) -> list[ProfileEntry]:
#     """
#     Search a shopper's long-term memories by meaning. With a `memory_type` it only looks at that type.
#     It returns the closest entries, at most `limit`.
#     """
#
#     types = []
#     if memory_type:
#         types.append(memory_type)
#
#     recall = await agent_memory.arecall(query, owner=user_id, types=types, limit=limit)
#
#     entries = []
#     for memory in recall.memories:
#         entries.append({"id": memory.id, "text": memory.text, "memoryType": memory.memory_type or "semantic", "topics": list(memory.topics)})
#     return entries
# ```
#
# </details>


# %% [markdown]
# ## Reading a shopper's entries, for the Memory tab


# %%
async def find_long_term_memories_by_user_id(user_id: str) -> list[ProfileEntry]:
    """A shopper's entries, for display. A search, so it returns the closest ones rather than every one."""

    return await search_long_term_memory(user_id=user_id, query="what the shopper likes and wants", limit=50)
