from agentic_trading_system.agent.news_agent import AnalyseAgent


async def main():
    agent = AnalyseAgent()
    await agent.call_llm()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
