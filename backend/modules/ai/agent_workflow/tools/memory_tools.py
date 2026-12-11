# %% [markdown]
# # The memory tool
#
# The tool the model calls to save something lasting about the shopper. The model decides when.
#
# - **Exercise 3B:** the `save_memory` tool. Step A is `create_long_term_memory` in `agent_memory/long_term_memory.py`.
#
# What we already know about the shopper is not looked up with a tool. It is recalled before every turn (see `recall_memories` in
# `nodes.py`), so the model has it from the first word.


# %%
from typing import Annotated

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from pydantic import BaseModel, Field

from backend.modules.ai.agent_memory.long_term_memory import create_long_term_memory


# %% [markdown]
# ## Exercise 3B: the `save_memory` tool
#
# **What to do:** make `save_memory_tool` a tool the model can call, and give it to the assistant.
#
# The description is what tells the model when to use it. Try it: say "I wear size M in tops", then check the new memory in the Agent Memory console in Redis Cloud.
#
# **Is a tool the only way?** No. Redis Agent Memory also finds long-term memories in the conversation by itself, in the
# background, so for most facts you do not need this tool at all. Write your own tool when you need something to be saved for
# sure, at the moment the shopper says it.
#
# You also do not always have to write the tool yourself. Every Redis Agent Memory store also serves an MCP endpoint. Through it,
# an agent can search and curate long-term memories, and submit documents for extraction, without a tool of your own.


# %%
class SaveMemoryInput(BaseModel):
    fact: str = Field(description='One lasting fact about the shopper, in the third person, for example "Wears size M in tops"')
    topics: list[str] | None = Field(default=None, description="Two or three short labels, for example ['size', 'tops']")
    user_id: Annotated[str, InjectedState("user_id")]


# TODO start (Exercise 3B): turn this function into a tool.
#   1. Add the `@tool(...)` decorator above it, with the name "save_memory", `args_schema=SaveMemoryInput` and a `description`.
#      The description tells the model when to save: a lasting preference the shopper states about themselves.
#   2. Save with `create_long_term_memory(user_id=..., text=..., memory_type="shopper_preference", topics=...)` and return what it answers.
#   3. Add the tool to the `memory_tools` list at the bottom of this file.
# TODO end (Exercise 3B)

async def save_memory_tool(fact: str, user_id: str, topics: list[str] | None = None) -> dict:
    """Save a lasting preference of the shopper as a long-term memory, so the assistant knows it in later conversations."""

    # TODO: save here, and return what the service answered.
    return {}


# %% [markdown]
# <details>
# <summary>Show solution</summary>
#
# ```python
# class SaveMemoryInput(BaseModel):
#     fact: str = Field(description='One lasting fact about the shopper, in the third person, for example "Wears size M in tops"')
#     topics: list[str] | None = Field(default=None, description="Two or three short labels, for example ['size', 'tops']")
#     user_id: Annotated[str, InjectedState("user_id")]
#
#
# @tool(
#     "save_memory",
#     args_schema=SaveMemoryInput,
#     description=(
#         "Save a lasting preference the shopper told you, for future conversations: a size, a favourite brand, a colour or material "
#         "they do not want, a budget, or a rule such as 'only show women's ranges'. Use it only when the shopper states it about "
#         "themselves. Do not save one-off requests such as what they are searching for right now."
#     ),
# )
# async def save_memory_tool(fact: str, user_id: str, topics: list[str] | None = None) -> dict:
#     """Save a lasting preference of the shopper as a long-term memory, so the assistant knows it in later conversations."""
#
#     response = await create_long_term_memory(user_id=user_id, text=fact, memory_type="shopper_preference", topics=topics)
#     return response.model_dump()
# ```
#
# </details>


# %% [markdown]
# ## The tools the assistant gets
#
# The assistant uses the tools in this list, next to the shop's own tools. The list starts empty, so the model cannot save a
# memory until you add the tool here.


# %%
memory_tools = []

# TODO (Exercise 3B): add `save_memory_tool` here when it is a tool.


# %% [markdown]
# <details>
# <summary>Show solution</summary>
#
# ```python
# memory_tools = [save_memory_tool]
# ```
#
# </details>
