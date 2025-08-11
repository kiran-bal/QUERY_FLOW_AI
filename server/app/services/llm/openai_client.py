from __future__ import annotations

import os
from typing import AsyncIterator, List, Dict
import httpx

from app.services.llm.base import LLMClient


class OpenAIClient(LLMClient):
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.openai.com/v1") -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url

    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        if not self.api_key:
            # Fallback to a helpful error message as a token stream
            yield "[OpenAI API key not set]"
            return

        async with httpx.AsyncClient(timeout=60.0) as client:
            url = f"{self.base_url}/chat/completions"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            data = {
                "model": model,
                "temperature": temperature,
                "stream": True,
                "messages": messages,
            }
            async with client.stream("POST", url, headers=headers, json=data) as resp:
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    if line.startswith("data: "):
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



