from agentic_trading_system.config import DEFAULT_BROKER
from agentic_trading_system.tool_call.tool_calling import ToolRegistry

registry = ToolRegistry(broker=DEFAULT_BROKER)


@registry.register_tool
def get_ohlcv_data(symbol: str, timeframe: str):
    pass
