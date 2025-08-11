import asyncio
from typing import AsyncIterator, List, Dict

from app.services.llm.base import LLMClient


class EchoClient(LLMClient):
    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        # Simple echo: streams back the last user message word by word
        text = "".join([m["content"] for m in messages if m["role"] == "user"])[-4000:]
        if not text:
            text = "(no input provided)"
        words = text.split()
        for w in words:
            await asyncio.sleep(0.02)
            yield w + " "



