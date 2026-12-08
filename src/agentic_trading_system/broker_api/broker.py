from abc import ABC, abstractmethod

from agentic_trading_system.broker_api.upstox import UpstoxBrokerAPI


class BrokerAPI(ABC):

    @abstractmethod
    async def get_ohlcv_data(self, symbol: str, timeframe: str) -> dict:
        pass


def create_broker_api(broker_name: str | None = None) -> UpstoxBrokerAPI:

    if broker_name == "UPSTOX" or broker_name is None:
        return UpstoxBrokerAPI()
    else:
        raise ValueError(f"Unsupported broker: {broker_name}")
