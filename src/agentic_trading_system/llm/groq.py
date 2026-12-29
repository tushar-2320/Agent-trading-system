import json
from typing import cast

import tiktoken
from openai import AsyncOpenAI, omit
from openai.types.chat import (ChatCompletionMessageParam,
                               ChatCompletionToolParam)

from agentic_trading_system.config import (FREE_TIER_MODEL, GROQ_BASE_URL,
                                           MAX_TOKEN)
from agentic_trading_system.llm.llm import Llm
from agentic_trading_system.logging import logger
from agentic_trading_system.tool_call.tool_calling import ToolRegistry

enc = tiktoken.get_encoding("o200k_base")


class Groq(Llm):

    def __init__(self, api_key: str, tools: ToolRegistry):
        self.client = AsyncOpenAI(
            base_url=GROQ_BASE_URL,
            api_key=api_key,
            timeout=60,
        )
        self.tools = tools

    async def generate_response(
        self,
        prompt: str,
        tools_schema: list[dict] | None = None,
    ) -> str:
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
                # stream=True,
                tools=_map_tool_to_openai_format(tools_schema)
                if tools_schema else omit,
            )
            response_message = response.choices[0].message

            if not response_message.tool_calls:
                logger.info(
                    "No tool calls in response returning with content: %s",
                    response_message.content)
                return response_message.content or ""

            messages.append(
                cast(
                    ChatCompletionMessageParam,
                    response_message.model_dump(
                        exclude_none=True,
                        include={"role", "content", "tool_calls"})))

            for call in response_message.tool_calls:
                if call.type != "function":
                    continue
                try:
                    logger.info("Executing tool call: %s with arguments: %s",
                                call.function.name, call.function.arguments)
                    result = await self.tools.execute(call.function.name,
                                                      call.function.arguments)
                    result = _limit_text(result) if FREE_TIER_MODEL else result
                except Exception as e:
                    logger.error("Error executing tool call: %s", e)

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, default=str),
                })
        return response.choices[0].message.content or ""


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


def _limit_text(text,
                max_tokens=MAX_TOKEN
                ):  # this to limit the tokens for free tier models.
    tokens = enc.encode(text)
    if len(tokens) <= max_tokens:
        return text
    return enc.decode(tokens[:max_tokens])
