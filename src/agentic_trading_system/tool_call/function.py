from agentic_trading_system.broker_api.broker import create_broker_api
from agentic_trading_system.config import DEFAULT_BROKER
from agentic_trading_system.tool_call.tool_calling import ToolRegistry

registry = ToolRegistry()
broker = create_broker_api(DEFAULT_BROKER)


@registry.register_tool
async def get_ohlcv_data(symbol: str, timeframe: str) -> dict:
    """
    Fetch OHLCV data for a given symbol and timeframe.

    Args:
        symbol (str): The stock symbol to fetch data for.
        timeframe (str): The timeframe for the OHLCV data (e.g., '1d', '1h')."""
    return await broker.get_ohlcv_data(symbol, timeframe)
