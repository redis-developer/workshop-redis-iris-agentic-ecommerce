"""The memory tool: what the model calls to save something lasting about the shopper. The model decides when.

What we already know about the shopper is not looked up with a tool. It is recalled before every turn (see `recall_memories` in
nodes.py), so the model has it from the first word."""

from typing import Annotated

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from pydantic import BaseModel, Field

from backend.modules.ai.agent_memory.long_term_memory import create_long_term_memory


class SaveMemoryInput(BaseModel):
    fact: str = Field(description='One lasting fact about the shopper, in the third person, for example "Wears size M in tops"')
    topics: list[str] | None = Field(default=None, description="Two or three short labels, for example ['size', 'tops']")
    user_id: Annotated[str, InjectedState("user_id")]


@tool(
    "save_memory",
    args_schema=SaveMemoryInput,
    description=(
        "Save a lasting preference the shopper told you, for future conversations: a size, a favourite brand, a colour or material "
        "they do not want, a budget, or a rule such as 'only show women's ranges'. Use it only when the shopper states it about "
        "themselves. Do not save one-off requests such as what they are searching for right now."
    ),
)
async def save_memory_tool(fact: str, user_id: str, topics: list[str] | None = None) -> dict:
    """Save a lasting preference of the shopper as a long-term memory, so the assistant knows it in later conversations."""

    response = await create_long_term_memory(user_id=user_id, text=fact, memory_type="shopper_preference", topics=topics)
    return response.model_dump()


memory_tools = [save_memory_tool]
