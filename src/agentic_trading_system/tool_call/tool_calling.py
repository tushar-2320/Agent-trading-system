import inspect
import json
from collections.abc import Callable
from types import UnionType
from typing import Union, get_args, get_origin, get_type_hints


class ToolRegistry:

    def __init__(
        self,
        broker: str | None = None,
    ):
        self._tools: dict = {}
        self._schemas: list = []
        self.broker = broker

    def register_tool(self, func: Callable):

        name = func.__name__

        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        self._tools[name] = func
        self._schemas.append(self._build_schema(func))

    def _python_type_to_json(self, py_type):

        type_map = {
            str: "string",
            int: "integer",
            float: "number",
            bool: "boolean",
            list: "array",
            dict: "object",
        }

        origin = get_origin(py_type)

        if origin in (Union, UnionType):
            args = get_args(py_type)
            non_none = [t for t in args if t is not type(None)]

            if len(non_none) == 1:
                return self._python_type_to_json(non_none[0])

        return type_map.get(origin or py_type, "string")

    def _build_schema(self, func: Callable):

        sig = inspect.signature(func)
        type_hints = get_type_hints(func)

        properties = {}
        required = []

        for name, param in sig.parameters.items():

            py_type = type_hints.get(name, str)

            properties[name] = {
                "type": self._python_type_to_json(py_type),
                "description": f"Parameter {name}",
            }

            if param.default is inspect.Parameter.empty:
                required.append(name)

        return {
            "type": "function",
            "function": {
                "name": func.__name__,
                "description": (func.__doc__ or "").strip(),
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                    "additionalProperties": False,
                },
            },
        }

    @property
    def schemas(self) -> list:
        return self._schemas

    async def execute(self, tool_name: str, arguments_json: str):

        if tool_name not in self._tools:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})

        try:
            kwargs = json.loads(arguments_json)

            if not isinstance(kwargs, dict):
                raise ValueError("Arguments must be a JSON object")

            func = self._tools[tool_name]

            if inspect.iscoroutinefunction(func):
                result = await func(**kwargs)
            else:
                result = func(**kwargs)

            return json.dumps({"result": result}, default=str)

        except Exception as e:
            return json.dumps({"error": str(e)})


registry = ToolRegistry()
