from google import genai

from agentic_trading_system.config import (DEFAULT_API_KEY, DEFAULT_BROKER,
                                           DEFAULT_LLM, DEFAULT_LLM_MODEL,
                                           jinjaenv)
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
        stream = await self.llm.aio.models.generate_content_stream(
            model=DEFAULT_LLM_MODEL,
            contents=self.sys_prompt,
        )
        async for chunk in stream:
            if chunk.text:
                print(chunk.text, end="", flush=True)

    def get_llm(self, llm: str, api_key: str) -> genai.Client:
        # if llm == "OPENAI":
        #     return AsyncOpenAI(api_key=api_key,base_url="https://generativelanguage.googleapis.com/v1beta/openai/",)
        client = None
        if llm == "GEMINI":
            client = genai.Client(api_key=api_key)
        if not client:
            raise ValueError("llm not initialized")
        return client
