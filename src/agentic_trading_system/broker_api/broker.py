from abc import ABC, abstractmethod

import aiohttp


class BrokerAPI(ABC):

    @abstractmethod
    async def get_ohlcv_data(self, symbol: str, timeframe: str) -> dict:
        pass

    async def get_market_news(self) -> str:
        url = "https://www.livemint.com/rss/markets"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                response.raise_for_status()
                data = await response.text()
                return data  # parse the XML data as needed.


def create_broker_api(broker_name: str | None = None) -> BrokerAPI:
    from agentic_trading_system.broker_api.upstox import UpstoxBrokerAPI

    if broker_name == "UPSTOX" or broker_name is None:
        return UpstoxBrokerAPI()
    else:
        raise ValueError(f"Unsupported broker: {broker_name}")
