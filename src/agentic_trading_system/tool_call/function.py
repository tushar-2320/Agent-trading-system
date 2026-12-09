from agentic_trading_system.broker_api.broker import create_broker_api
from agentic_trading_system.config import DEFAULT_BROKER
from agentic_trading_system.tool_call.tool_calling import ToolRegistry

registry = ToolRegistry()
broker = create_broker_api(DEFAULT_BROKER)


@registry.register_tool
async def get_market_news() -> str:
    """
    Fetches the latest market news.
    Returns:
        str: The latest market news in XML format.
    """
    return await broker.get_market_news()
