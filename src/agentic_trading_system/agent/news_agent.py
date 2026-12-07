from openai import AsyncOpenAI

from agentic_trading_system.config import DEFAULT_LLM, jinjaenv

sys_analysis_prompt_template = jinjaenv.get_template("analysis_prompt.jinja2")


class AnalyseAgent():

    def __init__(self):
        self.sys_prompt = sys_analysis_prompt_template
        self.llm = self.get_llm(DEFAULT_LLM)

    async def call_llm(self):
        stream = await self.llm.responses.create(model="gpt-4o",
                                                 messages=[{
                                                     "role":
                                                     "system",
                                                     "content":
                                                     self.sys_prompt
                                                 }],
                                                 stream=True)
        async for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)

    def get_llm(self, llm: str):
        if llm == "OPENAI":
            return AsyncOpenAI()
