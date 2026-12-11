"""What each step of a turn does. The order they run in, and where the turn branches, is in graph.py.

A step takes the state of the turn and returns what it adds to it. It can also write one line about what it did with
`get_stream_writer()`, and the page shows it. Everything else about a step, such as its name and how long it took, is reported
for it (see stream_events.py).

A step that is not written yet says "Not implemented yet" and changes nothing, so the turn carries on without it."""

import asyncio

from langchain_core.messages import SystemMessage
from langgraph.config import get_stream_writer

from backend.modules.ai.agent_memory.long_term_memory import search_long_term_memory
from backend.modules.ai.agent_workflow.prompts import build_system_prompt
from backend.modules.ai.agent_workflow.state import AgentState
from backend.modules.ai.agent_workflow.stream_events import STEPS
from backend.modules.ai.agent_workflow.tools.memory_tools import memory_tools
from backend.modules.ai.agent_workflow.tools.shop_tools import shop_tools
from backend.modules.ai.agent_workflow.utils import plural
from backend.modules.ai.providers.openai.chat_model import chat_model

# The tools the model can call
tools = [*shop_tools, *memory_tools]

# ---------- the steps of a turn ----------


async def match_intent(state: AgentState):
    """
    Work out what the shopper wants, with the Intent Router: "off_topic", "shop_policy", "search_products" and so on. The graph uses
    it to choose the route. When nothing matches well enough, there is no intent and the model decides.

    An off-topic message is refused here: the reply is the fixed refusal, with no memories and no model call, and the turn ends.
    """

    get_stream_writer()({"summary": "Not implemented yet", "info": ""})

    # TODO (Intent Router): match the message to an intent, and return its name as `intent`.
    # For "off_topic", also return the refusal as the reply, and `is_answered`: {"messages": [AIMessage(REFUSAL)], "is_answered": True}.
    return {}


async def answer_policy(state: AgentState):
    """
    The shopper asked about a shop policy, such as returns or delivery. If Agent Playbooks has an approved FAQ for it, that answer is
    the reply, as published: no memories, no model call. Otherwise nothing changes and the turn carries on to the model.
    """

    get_stream_writer()({"summary": "Not implemented yet", "info": ""})

    # TODO (Agent Playbooks): look the question up in the FAQs, and on a match return the answer as a message with `is_answered`.
    return {}


async def recall_memories(state: AgentState):
    """
    Before the model runs, look up what we already know about the shopper. They are then in the prompt from the start, so the
    assistant does not have to ask for them. Two lookups, merged:

    - the memories closest in meaning to what they just said;
    - their durable preferences (sizes, brands, budget, what to avoid), found by type and never left to similarity, because a message
      such as "hey" or "show me shirts" would not match them.

    The two lookups do not depend on each other, so they run together. The same memory can come from both, so each one is kept
    once, and the list is capped. A memory outage must not stop the turn:
    it carries on without memories.
    """

    try:
        by_meaning = search_long_term_memory(user_id=state["user_id"], query=state["message"], limit=8)
        preferences = search_long_term_memory(user_id=state["user_id"], query="what the shopper likes, wears and wants to avoid", memory_type="shopper_preference", limit=10)
        by_meaning_found, preferences_found = await asyncio.gather(by_meaning, preferences)
        found = by_meaning_found + preferences_found
    except Exception:
        found = []

    memories_by_id = {}
    for memory in found:
        memories_by_id[memory["id"]] = memory
    memories = list(memories_by_id.values())[:10]

    texts = []
    for memory in memories:
        texts.append(memory["text"])
    get_stream_writer()({"summary": f"Used {plural(len(memories), 'thing')} I remember about you", "info": " | ".join(texts) or "Nothing found"})
    return {"long_term_memories": memories}


async def look_up_playbook(state: AgentState):
    """
    Fetch what the shop wants the model to follow for this request, from Agent Playbooks: the returns FAQ and the returns Skill for a
    return, or the compare Skill for a comparison. It is put in the prompt. For other requests there is nothing to fetch.
    """

    get_stream_writer()({"summary": "Not implemented yet", "info": ""})

    # TODO (Agent Playbooks): fetch the FAQ or the Skill for the intent, and return its text as `playbook`.
    return {}


async def agent(state: AgentState):
    """
    One call to the model. The system prompt holds what we remember about the shopper (put there by `recall_memories`), the guidance
    from the playbook and the summary of the earlier conversation. The model answers, or asks for tools: if its reply asks for tools,
    the graph runs them and comes back here.
    """

    system_prompt = build_system_prompt(state["long_term_memories"], state["conversation_summary"], state["playbook"])
    response = await chat_model().bind_tools(tools).ainvoke([SystemMessage(system_prompt), *state["messages"]])

    if response.tool_calls:
        choices = []
        names = []
        for call in response.tool_calls:
            choices.append(STEPS[call["name"]]["choice"])
            names.append(call["name"])
        get_stream_writer()({"summary": " · ".join(choices), "info": "Tool: " + ", ".join(names)})
    else:
        get_stream_writer()({"summary": "Write the reply", "info": "The model answered"})
    return {"messages": [response]}
