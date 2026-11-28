from agentic_trading_system.tool_call.tool_calling import ToolRegistry

registry = ToolRegistry()


@registry.register_tool
def get_ohlcv_data(symbol: str, timeframe: str):
    """
    Get OHLCV data for a given symbol and timeframe.
    """
