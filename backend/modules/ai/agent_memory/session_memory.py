# %% [markdown]
# # Where a conversation is kept
#
# A conversation is a session in Redis Agent Memory. The service stores each message as an event, in order, and writes a summary of
# the older messages once the conversation gets long (you set when, in the Redis Cloud console).
#
# **Exercise 2A** is the two functions that read the session and add messages to it. Step B is in
# `ai/agent_workflow/index.py`.


# %%
import asyncio
from typing import Literal, TypedDict

from redis_iris.agent_memory import errors

from backend.modules.ai.agent_memory.client import agent_memory


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class Conversation(TypedDict):
    messages: list[Message]
    # What the service wrote about the older part of the conversation. None until there is one.
    summary: str | None


# %% [markdown]
# ## Exercise 2A: read the session back
#
# **What to do:** read the session with `conversation.atranscript()`, and return its messages and its summary.
#
# - `agent_memory.conversation(owner=user_id, session_id=session_id)` is this shopper's conversation in this session.
# - `transcript.turns` are the messages, in order. Each is a pair: the role (`"user"` or `"assistant"`) and the text.
# - `transcript.summary` is what the service wrote about the older messages, once the conversation got long. It is not always there.
# - A session that does not exist yet is the normal first-turn case: it has no messages and no summary.


# %%
async def find_conversation_by_session_id(user_id: str, session_id: str) -> Conversation:
    """
    Everything the service still holds for this session: its messages, in order, and a summary of the older ones once the
    conversation got long. A session that does not exist yet is the normal first-turn case, so it gives an empty conversation.
    """

    # TODO start (Exercise 2A): read the session with `await agent_memory.conversation(owner=user_id, session_id=session_id).atranscript()`.
    # Return its turns as messages, and its summary. A session that does not exist yet raises `errors.NotFoundErrorResponseContent`:
    # that is the first turn, so give an empty conversation.
    # Until you write this, the assistant has no memory of the conversation.

    return {"messages": [], "summary": None}

    # TODO end (Exercise 2A)


# %% [markdown]
# <details>
# <summary>Show solution</summary>
#
# ```python
# async def find_conversation_by_session_id(user_id: str, session_id: str) -> Conversation:
#     """
#     Everything the service still holds for this session: its messages, in order, and a summary of the older ones once the
#     conversation got long. A session that does not exist yet is the normal first-turn case, so it gives an empty conversation.
#     """
#
#     try:
#         transcript = await agent_memory.conversation(owner=user_id, session_id=session_id).atranscript()
#     except errors.NotFoundErrorResponseContent:
#         return {"messages": [], "summary": None}
#
#     messages = []
#     for role, text in transcript.turns:
#         messages.append({"role": role, "content": text})
#     return {"messages": messages, "summary": transcript.summary}
# ```
#
# </details>


# %% [markdown]
# ## Exercise 2A: add a message to the session
#
# **What to do:** add one message to the session with `conversation.auser(text)` for the shopper's message, or
# `conversation.aassistant(text)` for the assistant's.
#
# Every message says who it is from. The first message sets the session's owner, so it must be the shopper's. `auser` labels a
# message with the shopper, and `aassistant` with the assistant (`shopping-assistant`, set in `agent_memory/client.py`). If the
# assistant's replies were labeled with the shopper's ID, the service would read "Here are two shirts I found" as something the
# shopper said.


# %%
async def save_message(session_id: str, user_id: str, message: Message) -> None:
    """
    Add one message to the session. The service extracts long-term memories from the session afterwards.
    The shopper's messages are from the shopper, and the assistant's are from the assistant.
    """

    # TODO start (Exercise 2A): add the message to the session with `conversation.auser(...)` or `conversation.aassistant(...)`.
    # Until you write this, nothing is stored.

    return None

    # TODO end (Exercise 2A)


# %% [markdown]
# <details>
# <summary>Show solution</summary>
#
# ```python
# async def save_message(session_id: str, user_id: str, message: Message) -> None:
#     """
#     Add one message to the session. The service extracts long-term memories from the session afterwards.
#
#     Every message says who it is from. The first message sets the session's owner, so it must be the shopper's. `auser` labels a
#     message with the shopper, and `aassistant` with the assistant (`shopping-assistant`, set in `agent_memory/client.py`). If the
#     assistant's replies were labeled with the shopper's ID, the service would read "Here are two shirts I found" as something the
#     shopper said.
#     """
#
#     conversation = agent_memory.conversation(owner=user_id, session_id=session_id)
#     if message["role"] == "assistant":
#         await conversation.aassistant(message["content"])
#     else:
#         await conversation.auser(message["content"])
# ```
#
# </details>


# %% [markdown]
# ## Earlier conversations


# %%
class SessionEntry(TypedDict):
    session_id: str
    # The shopper's first message, cut short
    title: str
    # When the session began, in seconds
    started_at: float


# How many of the shopper's latest sessions we read, and how long a title is
MAX_SESSIONS_READ = 20
MAX_TITLE_LENGTH = 50


async def list_sessions_by_user_id(user_id: str) -> list[SessionEntry]:
    """
    The shopper's earlier conversations, newest first, each with a title (their first message) and when it began. The service lists
    only the IDs of the sessions, so we read the latest ones and take the title and the time from each. A session that cannot be
    read, or that has nothing from the shopper in it, is left out.
    """

    session_ids = (await agent_memory.asessions(owner=user_id))[-MAX_SESSIONS_READ:]
    reads = []
    for session_id in session_ids:
        reads.append(agent_memory.conversation(owner=user_id, session_id=session_id).atranscript())
    transcripts = await asyncio.gather(*reads, return_exceptions=True)

    entries = []
    for session_id, transcript in zip(session_ids, transcripts):
        if isinstance(transcript, Exception) or not transcript.events:
            continue
        first_message = next((text for role, text in transcript.turns if role == "user"), None)
        if not first_message:
            continue
        title = first_message if len(first_message) <= MAX_TITLE_LENGTH else first_message[:MAX_TITLE_LENGTH].rstrip() + "…"
        entries.append({"session_id": session_id, "title": title, "started_at": transcript.events[0].created_at.timestamp()})

    entries.sort(key=lambda entry: entry["started_at"], reverse=True)
    return entries


async def find_session_of_user(user_id: str, session_id: str) -> Conversation | None:
    """
    One of the shopper's sessions, to open it again. None if there is no such session, or if it is somebody else's: the service does
    not check who asks, so this does.
    """

    try:
        transcript = await agent_memory.conversation(owner=user_id, session_id=session_id).atranscript()
    except errors.NotFoundErrorResponseContent:
        return None
    if transcript.owner != user_id:
        return None

    messages = []
    for role, text in transcript.turns:
        messages.append({"role": role, "content": text})
    return {"messages": messages, "summary": transcript.summary}


async def delete_conversation_by_session_id(session_id: str) -> None:
    """Delete this session, with everything in it."""

    await agent_memory.client.delete_session_memory_async(session_id=session_id)
