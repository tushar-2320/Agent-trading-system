import inspect
import json
from collections.abc import Callable
from typing import get_type_hints


class ToolRegistry:

    def __init__(self):
        self._tools = {}
        self._schemas = []

    def register_tool(self, func: Callable):

        self._tools["name"] = func.__name__
        self._tools["description"] = func.__doc__
        self._schemas.append(self._build_schema(func))

    def _build_schema(self, func: Callable):
        sig = inspect.signature(func)
        type_hints = get_type_hints(func)

        type_map = {
            str: "string",
            int: "integer",
            float: "number",
            bool: "boolean"
        }
        properties = {}
        required = []

        for param_name, param in sig.parameters.items():
            py_type = type_hints.get(param_name, str)
            properties[param_name] = {
                "type": type_map.get(py_type, "string"),
                "description": f"Parameter {param_name}"
            }
            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        return {
            "type": "function",
            "function": {
                "name": func.__name__,
                "description": (func.__doc__ or "").strip(),
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }

    @property
    def schemas(self) -> list[dict]:
        """Pass this list directly to the LLM API's `tools=` parameter."""
        return self._schemas

    async def execute(self, tool_name: str, arguments_json: str) -> str:
        """Parses the LLM's JSON arguments, calls the function, and returns a string."""
        if tool_name not in self._tools:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})

        try:
            kwargs = json.loads(arguments_json)
            result = self._tools[tool_name](**kwargs)
            return json.dumps({"result": result})
        except Exception as e:
            return json.dumps({"error": str(e)})
