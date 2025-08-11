from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Dict, Any


class LLMClient(ABC):
    @abstractmethod
    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        ...



