from abc import ABC, abstractmethod
from typing import Any

from openai.types.chat import ChatCompletionMessage


class Llm(ABC):

    @abstractmethod
    async def generate_response(
        self,
        prompt: str,
        tools: list[dict] | None = None,
    ) -> ChatCompletionMessage | Any:
        pass


def get_llm(llm: str, api_key: str):
    # if llm == "OPENAI":
    #     return AsyncOpenAI(api_key=api_key,base_url="https://generativelanguage.googleapis.com/v1beta/openai/",)
    if llm == "GEMINI":
        from agentic_trading_system.llm.gemini import Gemini
        return Gemini(api_key=api_key)

    if llm == "CEREBRAS":
        from agentic_trading_system.llm.cerebras import Cerebras
        return Cerebras(api_key=api_key)
    if llm == "GROQ":
        from agentic_trading_system.llm.groq import Groq
        return Groq(api_key=api_key)
    else:
        raise ValueError("llm not initialized")
