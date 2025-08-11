from __future__ import annotations

import os
from typing import AsyncIterator, List, Dict
import httpx
import json

from app.services.llm.base import LLMClient


class MistralClient(LLMClient):
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.mistral.ai/v1") -> None:
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        self.base_url = base_url

    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        if not self.api_key:
            yield "[Mistral API key not set]"
            return

        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            url = f"{self.base_url}/chat/completions"
            async with client.stream("POST", url, headers=headers, json=payload) as resp:
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    d = line[len("data: "):]
                    if d.strip() == "[DONE]":
                        break
                    try:
                        obj = json.loads(d)
                        delta = obj.get("choices", [{}])[0].get("delta", {}).get("content")
                        if delta:
                            yield delta
                    except Exception:
                        continue



