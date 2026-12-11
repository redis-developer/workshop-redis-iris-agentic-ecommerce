"""Everything about the model and Redis Iris. Code outside this folder imports only what is listed here."""

from backend.modules.ai.providers.openai.embeddings import embed_text

__all__ = ["embed_text"]
