import json

from openai.types.chat import (ChatCompletionMessage,
                               ChatCompletionMessageParam,
                               ChatCompletionToolParam)

from agentic_trading_system.config import (DEFAULT_BROKER, DEFAULT_LLM,
                                           GROQ_API_KEY, jinjaenv)
from agentic_trading_system.llm.llm import get_llm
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
        )

    async def call_llm(self):

        # messages: list[ChatCompletionMessageParam] = [{
        #     "role":
        #     "system",
        #     "content":
        #     self.sys_prompt
        # }]
        messages = self.sys_prompt

        for _ in range(5):
            response = await self.llm.generate_response(
                prompt=messages,
                tools=self.tools_schemas,
            )

            assert isinstance(response, ChatCompletionMessage)

            if not response.tool_calls:
                return response.content or ""

            messages.append(
                ChatCompletionMessageParam,
                response.model_dump(exclude_none=True,
                                    include={"role", "content", "tool_calls"}))

            for call in response.tool_calls:
                if call.type != "function":
                    continue
                try:
                    args = json.loads(call.function.arguments)
                    result = await self.tools.execute(call.function.name,
                                                      **args)
                except Exception as e:
                    result = {"error": str(e)}

                response.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, default=str),
                })
