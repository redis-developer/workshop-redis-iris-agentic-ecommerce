"""Turning text into a vector of numbers that stands for its meaning, with OpenAI."""

from functools import cache

from backend.config import config


@cache
def embeddings_model():
    """The OpenAI model that makes embeddings. It is created the first time it is needed, and then reused."""

    # Imported here, so that loading the app does not start the OpenAI client until it is needed
    from langchain_openai import OpenAIEmbeddings

    return OpenAIEmbeddings(model=config.embedding_model, dimensions=config.embedding_dimensions)


async def embed_text(text: str) -> list[float]:
    """Turn text into a list of numbers (a vector) that stands for its meaning. Texts with a similar meaning give vectors that are close to each other."""

    return await embeddings_model().aembed_query(text)
