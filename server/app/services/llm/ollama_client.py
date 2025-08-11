from __future__ import annotations

import os
from typing import AsyncIterator, List, Dict
import httpx

from app.services.llm.base import LLMClient


class OllamaClient(LLMClient):
    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        # Extract model name by removing 'ollama:' prefix if present
        model_name = model.replace("ollama:", "") if model.startswith("ollama:") else model
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            url = f"{self.base_url}/api/chat"
            data = {
                "model": model_name,
                "messages": messages,
                "stream": True,
                "options": {"temperature": temperature},
            }
            async with client.stream("POST", url, json=data) as resp:
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        import json
                        obj = json.loads(line)
                        token = obj.get("message", {}).get("content")
                        if token:
                            yield token
                    except Exception:
                        continue



