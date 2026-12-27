import asyncio

from openai.types.chat import ChatCompletionToolParam

from agentic_trading_system.config import (DEFAULT_BROKER, DEFAULT_LLM,
                                           GROQ_API_KEY, jinjaenv)
from agentic_trading_system.llm.llm import get_llm
from agentic_trading_system.logging import logger
from agentic_trading_system.tool_call import function  # noqa: F401
from agentic_trading_system.tool_call.tool_calling import registry

sys_analysis_prompt_template = jinjaenv.get_template("analysis_prompt.jinja2")


class AnalyseAgent():

    def __init__(self):
        self.broker = DEFAULT_BROKER
        self.tools = registry if registry else None
        self.tools_schemas: list[
            ChatCompletionToolParam] = registry.schemas if registry.schemas else None
        self.sys_prompt = sys_analysis_prompt_template.render(
            tools=self.tools_schemas, )
        self.llm = get_llm(
            llm=DEFAULT_LLM,
            api_key=GROQ_API_KEY,
            tools=self.tools,
        )

    async def call_llm(self):
        logger.info("Calling LLM")
        messages = self.sys_prompt
        async for piece in self.llm.generate_response(messages,
                                                      self.tools_schemas):
            print(piece, end="", flush=True)
            await asyncio.sleep(0.03)
