from openai import AsyncOpenAI, omit
from openai.types.chat import (ChatCompletionMessage,
                               ChatCompletionMessageParam,
                               ChatCompletionToolParam)

from agentic_trading_system.llm.llm import Llm


class Groq(Llm):

    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=api_key,
            timeout=60,
        )

    async def generate_response(
        self,
        prompt: str,
        tools: list[dict] | None = None,
    ) -> ChatCompletionMessage:
        messages: list[ChatCompletionMessageParam] = [{
            "role": "system",
            "content": prompt
        }]
        stream = await self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            temperature=0.2,
            # stream=True,
            tools=_map_tool_to_openai_format(tools) if tools else omit,
        )
        return stream.choices[0].message


def _map_tool_to_openai_format(
        spec: list[dict]) -> list[ChatCompletionToolParam]:
    _tools: list[ChatCompletionToolParam] = []
    for s in spec:
        _tools.append({
            "type": "function",
            "function": {
                "name": s["function"]["name"],
                "description": s["function"]["description"],
                "parameters": s["function"]["parameters"],
            },
        })
    return _tools
