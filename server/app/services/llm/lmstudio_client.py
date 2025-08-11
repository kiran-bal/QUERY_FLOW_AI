from __future__ import annotations

import os
from typing import AsyncIterator, List, Dict
import httpx

from app.services.llm.base import LLMClient


class LMStudioClient(LLMClient):
    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = base_url or os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234/v1")

    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=60.0) as client:
            url = f"{self.base_url}/chat/completions"
            data = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "stream": True,
            }
            async with client.stream("POST", url, json=data) as resp:
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    payload = line[len("data: "):]
                    if payload.strip() == "[DONE]":
                        break
                    try:
                        import json
                        obj = json.loads(payload)
                        delta = obj.get("choices", [{}])[0].get("delta", {}).get("content")
                        if delta:
                            yield delta
                    except Exception:
                        continue



