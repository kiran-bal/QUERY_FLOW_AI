from __future__ import annotations

import os
from typing import AsyncIterator, List, Dict
import httpx
import json

from app.services.llm.base import LLMClient


class AnthropicClient(LLMClient):
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.anthropic.com") -> None:
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.base_url = base_url

    async def astream(self, *, messages: List[Dict[str, str]], model: str, temperature: float = 0.2) -> AsyncIterator[str]:
        if not self.api_key:
            yield "[Anthropic API key not set]"
            return

        # Transform OpenAI-like messages to Anthropic schema
        system = None
        user_assistant_msgs = []
        for m in messages:
            if m["role"] == "system":
                system = (system + "\n\n" + m["content"]) if system else m["content"]
            else:
                user_assistant_msgs.append({"role": m["role"], "content": m["content"]})

        payload = {
            "model": model,
            "max_tokens": 1024,
            "messages": user_assistant_msgs,
            "temperature": temperature,
            "stream": True,
        }
        if system:
            payload["system"] = system

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            url = f"{self.base_url}/v1/messages"
            async with client.stream("POST", url, headers=headers, json=payload) as resp:
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    d = line[len("data: "):]
                    if d.strip() == "[DONE]":
                        break
                    try:
                        obj = json.loads(d)
                        if obj.get("type") == "content_block_delta":
                            delta = obj.get("delta", {}).get("text")
                            if delta:
                                yield delta
                    except Exception:
                        continue



