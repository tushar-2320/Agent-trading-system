from abc import ABC, abstractmethod


class Agent(ABC):

    @abstractmethod
    async def call_llm(self):
        pass
