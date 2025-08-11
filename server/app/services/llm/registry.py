from __future__ import annotations

from typing import Dict, List
from app.core.config import get_settings

from app.services.llm.base import LLMClient
from app.services.llm.echo_client import EchoClient
from app.services.llm.openai_client import OpenAIClient
from app.services.llm.ollama_client import OllamaClient
from app.services.llm.lmstudio_client import LMStudioClient
from app.services.llm.anthropic_client import AnthropicClient
from app.services.llm.mistral_client import MistralClient


class LLMRegistry:
    def __init__(self) -> None:
        self._clients: Dict[str, LLMClient] = {
            "local:echo": EchoClient(),
        }

    def resolve(self, model: str) -> LLMClient:
        if model.startswith("openai:"):
            return OpenAIClient()
        if model.startswith("ollama:"):
            return OllamaClient()
        if model.startswith("lmstudio:"):
            return LMStudioClient()
        if model.startswith("anthropic:"):
            return AnthropicClient()
        if model.startswith("mistral:"):
            return MistralClient()
        # default fallback
        return self._clients.get("local:echo", EchoClient())

    def available_models(self) -> List[dict]:
        settings = get_settings()
        combined = []
        if settings.local_models:
            combined.extend(settings.local_models)
        if settings.cloud_models:
            combined.extend(settings.cloud_models)
        # Ensure echo demo exists
        if not any(m.get("id") == "local:echo" for m in combined):
            combined.append({"id": "local:echo", "label": "Local Echo (demo)"})
        return combined


