from collections.abc import AsyncIterator

from google import genai

from agentic_trading_system.llm.llm import Llm


class Gemini(Llm):

    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    async def generate_response(
        self,
        prompt: str,
        tools: list[dict] | None = None,
    ) -> AsyncIterator[str]:
        # TODO: Implement the logic using generator.
        stream = await self.client.aio.models.generate_content_stream(
            model="gemini-1.5-turbo",
            contents=prompt,
        )
        response_text = ""
        async for chunk in stream:
            if chunk.text:
                response_text += chunk.text
                yield chunk.text
        # return response_text
