import json
from collections.abc import AsyncIterator

import tiktoken
from openai import AsyncOpenAI, omit
from openai.types.chat import (ChatCompletionMessageFunctionToolCallParam,
                               ChatCompletionMessageParam,
                               ChatCompletionToolParam)

from agentic_trading_system.config import FREE_TIER_MODEL
from agentic_trading_system.llm.llm import Llm
from agentic_trading_system.logging import logger
from agentic_trading_system.tool_call.tool_calling import ToolRegistry

enc = tiktoken.get_encoding("o200k_base")


class Groq(Llm):

    def __init__(self, api_key: str, tools: ToolRegistry):
        self.client = AsyncOpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=api_key,
            timeout=60,
        )
        self.tools = tools

    async def generate_response(
        self,
        prompt: str,
        tools_schema: list[dict] | None = None,
    ) -> AsyncIterator[str]:
        messages: list[ChatCompletionMessageParam] = [{
            "role": "user",
            "content": prompt
        }]
        logger.info("Generating response")
        for idx in range(5):
            logger.info("Attempt %d", idx + 1)
            response = await self.client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=messages,
                temperature=0.2,
                stream=True,
                tools=_map_tool_to_openai_format(tools_schema)
                if tools_schema else omit,
            )
            content = ""
            calls: dict[int, ChatCompletionMessageFunctionToolCallParam] = {}
            async for chunk in response:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                if delta.content:
                    content += delta.content
                    yield delta.content
                for tc in delta.tool_calls or []:
                    call = calls.setdefault(
                        tc.index, {
                            "id": "",
                            "type": "function",
                            "function": {
                                "name": "",
                                "arguments": ""
                            },
                        })
                    if tc.id:
                        call["id"] = tc.id
                    if tc.function:
                        call["function"]["name"] += tc.function.name or ""
                        call["function"][
                            "arguments"] += tc.function.arguments or ""
            if not calls:
                return
            messages.append({
                "role": "assistant",
                "content": content or None,
                "tool_calls": list(calls.values()),
            })
            for call in calls.values():
                try:
                    result = await self.tools.execute(
                        call["function"]["name"],
                        call["function"]["arguments"])
                    if FREE_TIER_MODEL:
                        result = _limit_text(result)
                except Exception as e:
                    logger.exception("Error executing tool call")
                    result = f"Tool failed: {e}"

                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result, default=str),
                })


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


def _limit_text(
        text,
        max_tokens=4000):  # this to limit the tokens for free tier models.
    tokens = enc.encode(text)
    if len(tokens) <= max_tokens:
        return text
    return enc.decode(tokens[:max_tokens])
