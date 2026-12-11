"""The model that runs the shopping assistant, with OpenAI."""

from functools import cache

from backend.config import config


@cache
def chat_model():
    """The OpenAI chat model. It is created the first time it is needed, and then reused."""

    # Imported here, so that loading the app does not start the OpenAI client until it is needed
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=config.chat_model, temperature=0, stream_usage=True)
