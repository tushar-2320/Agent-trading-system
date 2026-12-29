from enum import Enum

from pydantic import BaseModel

from agentic_trading_system.agent.agent import Agent
from agentic_trading_system.config import (DEFAULT_BROKER, DEFAULT_LLM,
                                           GROQ_API_KEY, jinjaenv)
from agentic_trading_system.llm.llm import get_llm
from agentic_trading_system.logging import logger


class TaskType(Enum):
    NEWS = "NEWS"
    CHART = "CHART"
    FINISH = "FINISH"


class MasterAgentStructuredOutput(BaseModel):
    next: TaskType
    instruction: str
    final: str | None = None


sys_master_agent_prompt_template = jinjaenv.get_template("master_agent.jinja2")


class MasterAgent(Agent):

    def __init__(self):
        self.broker = DEFAULT_BROKER
        self.sys_prompt = sys_master_agent_prompt_template.render()
        self.llm = get_llm(
            llm=DEFAULT_LLM,
            api_key=GROQ_API_KEY,
        )

    async def call_llm(self):
        logger.info("Running news agent")
        messages = self.sys_prompt
        response = await self.llm.generate_response(
            prompt=messages,
            tools_schema=self.tools_schemas,
        )
        logger.info("LLM Response: %s", response.strip('```json').strip('```'))
        if not response:
            return None
