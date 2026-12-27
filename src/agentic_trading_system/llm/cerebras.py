from collections.abc import AsyncIterator

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from agentic_trading_system.config import CREBRAS_API_URL
from agentic_trading_system.llm.llm import Llm


class Cerebras(Llm):

    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(
            base_url=CREBRAS_API_URL,
            api_key=api_key,
            timeout=60,
        )

    async def generate_response(
        self,
        prompt: str,
        tools: list[dict] | None = None,
    ) -> AsyncIterator[str]:
        messages: list[ChatCompletionMessageParam] = [
            {
                "role": "system",
                "content": prompt
            },
        ]

        stream = await self.client.chat.completions.create(
            model="llama-3.3-70b",
            messages=messages,
            temperature=0.2,
            stream=True,
        )
        parts = []
        on_token = None
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                token = chunk.choices[0].delta.content
                parts.append(token)
                if on_token:
                    on_token(token)
            yield "".join(parts)
