import json

from openai.types.chat import ChatCompletionToolParam
from pydantic import BaseModel

from agentic_trading_system.agent.agent import Agent
from agentic_trading_system.config import (DEFAULT_BROKER, DEFAULT_LLM,
                                           GROQ_API_KEY, jinjaenv)
from agentic_trading_system.llm.llm import get_llm
from agentic_trading_system.logging import logger
from agentic_trading_system.tool_call import function  # noqa: F401
from agentic_trading_system.tool_call.tool_calling import registry

sys_analysis_prompt_template = jinjaenv.get_template("analysis_prompt.jinja2")


class AnalysedStocks(BaseModel):
    ticker: str
    company_name: str
    sector: str
    evidence_type: str
    performance_metric: str | None = None
    price_change_pct: int | None = None
    source: str
    published_date: str


class NewsAgentOutputStructure(BaseModel):
    market_analysis: str
    top_performing_stocks: list[AnalysedStocks]


class AnalyseAgent(Agent):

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

    async def call_llm(self) -> NewsAgentOutputStructure | None:
        logger.info("Running news agent")
        messages = self.sys_prompt
        response = await self.llm.generate_response(
            prompt=messages,
            tools_schema=self.tools_schemas,
        )
        logger.info("LLM Response: %s", response.strip('```json').strip('```'))
        if not response:
            return None

        return _validate_response(json.loads(response))


def _validate_response(response: dict) -> NewsAgentOutputStructure:
    return NewsAgentOutputStructure.model_validate(response)
