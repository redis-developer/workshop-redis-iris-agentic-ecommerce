from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.outputs import LLMResult


class UsageCallbackHandler(AsyncCallbackHandler):
    """
    Adds up the token usage of every model call in a run. Create one for each turn and pass it in the run's config:
    `{"callbacks": [usage_handler]}`. Then read the totals from `usage_handler.usage`.
    """

    def __init__(self) -> None:
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0

    async def on_llm_end(self, response: LLMResult, **kwargs) -> None:
        for batch in response.generations:
            for generation in batch:
                usage_metadata = getattr(getattr(generation, "message", None), "usage_metadata", None)
                if not usage_metadata:
                    continue
                self.input_tokens += usage_metadata.get("input_tokens", 0)
                self.output_tokens += usage_metadata.get("output_tokens", 0)
                self.total_tokens += usage_metadata.get("total_tokens", 0)

    @property
    def usage(self) -> dict:
        """The totals, in the names the page reads."""

        return {"input_tokens": self.input_tokens, "output_tokens": self.output_tokens, "total_tokens": self.total_tokens}
