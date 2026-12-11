"""Runs one turn of the assistant: reads the conversation, runs the graph, and records the reply."""

import logging
import time

from langchain_core.messages import HumanMessage

from backend.modules.ai.agent_memory.session_memory import Conversation, find_conversation_by_session_id, save_message
from backend.modules.ai.agent_workflow.nodes import tools
from backend.modules.ai.agent_workflow.prompts import history_for_prompt
from backend.modules.ai.agent_workflow.stream_events import STREAM_MODES, Send, read_run
from backend.modules.ai.agent_workflow.usage import UsageCallbackHandler
from backend.modules.ai.context_gateway.tools import fetch_product_catalog_tools

logger = logging.getLogger(__name__)


graph = None


async def start_agent() -> None:
    """Build the assistant. It is built when the app starts, because the Gateway's tools are loaded from its server."""

    global graph
    from backend.modules.ai.agent_workflow.graph import build_graph

    # The Gateway's product catalog tools are added to the assistant's own before the graph is built
    tools.extend(fetch_product_catalog_tools())
    graph = build_graph()


async def record_message_and_read_conversation(user_id: str, session_id: str, message: str) -> Conversation:
    """
    Add the shopper's message to the session in Agent Memory, then read the conversation back, which ends with this message. A memory
    outage must not stop the turn: it carries on with just the message.
    """

    try:
        await save_message(session_id, user_id, {"role": "user", "content": message})
        return await find_conversation_by_session_id(user_id, session_id)
    except Exception:
        logger.exception("Agent Memory did not take the message: carrying on without the conversation")
        return {"messages": [{"role": "user", "content": message}], "summary": None}


async def record_reply(user_id: str, session_id: str, reply: str) -> None:
    """Add the reply to the session, so the next turn can read it and the service can extract memories from it."""

    try:
        await save_message(session_id, user_id, {"role": "assistant", "content": reply})
    except Exception:
        logger.exception("Agent Memory did not take the reply")


async def run_turn(user_id: str, session_id: str, message: str, send: Send) -> None:
    """
    One turn: read the conversation from the session in Agent Memory, run the graph for the shopper's message and send what happens to
    `send` as it happens (see stream_events.py), then record the reply in the session. The last event is "done".
    """

    usage_handler = UsageCallbackHandler()
    started = time.perf_counter()

    conversation = await record_message_and_read_conversation(user_id, session_id, message)
    messages = history_for_prompt(conversation)
    if not messages or messages[-1].content != message:
        # The service does not have the message yet: the model must see it anyway
        messages.append(HumanMessage(message))

    stream = graph.astream(
        {
            "user_id": user_id,
            "session_id": session_id,
            "message": message,
            "messages": messages,
            "conversation_summary": conversation["summary"],
            "intent": None,
            "is_answered": False,
            "playbook": None,
            "long_term_memories": [],
        },
        # `configurable` is how the tools learn who is asking. The handler adds up the tokens of every model call.
        {"configurable": {"user_id": user_id, "session_id": session_id}, "recursion_limit": 12, "callbacks": [usage_handler]},
        stream_mode=STREAM_MODES,
        version="v2",
    )
    final_state = await read_run(stream, send)

    reply = final_state["messages"][-1].text
    if reply:
        await record_reply(user_id, session_id, reply)
    send({"event": "done", "data": {"seconds": round(time.perf_counter() - started, 1), **usage_handler.usage}})
