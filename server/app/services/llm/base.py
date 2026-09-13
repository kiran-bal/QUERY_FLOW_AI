from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class LLMClient(ABC):
    @abstractmethod
    async def astream(self, *, messages: list[dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        ...



