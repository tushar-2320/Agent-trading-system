from agentic_trading_system.broker_api.broker import BrokerAPI


class UpstoxBrokerAPI(BrokerAPI):

    def __init__(self):
        pass

    async def get_ohlcv_data(self, symbol: str, timeframe: str) -> dict:

        return {}
