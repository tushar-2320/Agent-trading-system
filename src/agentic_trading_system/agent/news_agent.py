from openai import AsyncOpenAI

from agentic_trading_system.config import (DEFAULT_API_KEY, DEFAULT_BROKER,
                                           DEFAULT_LLM, jinjaenv)
from agentic_trading_system.tool_call import function  # noqa: F401
from agentic_trading_system.tool_call.tool_calling import registry

sys_analysis_prompt_template = jinjaenv.get_template("analysis_prompt.jinja2")


class AnalyseAgent():

    def __init__(self):
        self.broker = DEFAULT_BROKER
        self.sys_prompt = sys_analysis_prompt_template.render(
            tools=registry.schemas)
        self.llm = self.get_llm(
            llm=DEFAULT_LLM,
            api_key=DEFAULT_API_KEY,
        )

    async def call_llm(self):
        stream = await self.llm.responses.create(model="gpt-4o",
                                                 input=[{
                                                     "role":
                                                     "system",
                                                     "content":
                                                     self.sys_prompt
                                                 }],
                                                 stream=True)
        async for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)

    def get_llm(self, llm: str, api_key: str):
        if llm == "OPENAI":
            return AsyncOpenAI(api_key=api_key)
