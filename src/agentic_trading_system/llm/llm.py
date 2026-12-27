from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from agentic_trading_system.tool_call.tool_calling import ToolRegistry


class Llm(ABC):

    @abstractmethod
    def generate_response(
        self,
        prompt: str,
        tools_schema: list[dict] | None = None,
    ) -> AsyncIterator[str]:
        pass


def get_llm(
    llm: str,
    api_key: str,
    tools: ToolRegistry,
) -> Llm:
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
        return Groq(
            api_key=api_key,
            tools=tools,
        )
    else:
        raise ValueError("llm not initialized")
