from typing import Literal

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class RAGConfig(BaseModel):
    enabled: bool = True
    top_k: int = 5
    source_ids: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    messages: list[Message]
    model: str = "ollama:qwen2.5:1.5b"
    temperature: float = 0.2
    agent_prompt: str | None = None
    rag: RAGConfig = Field(default_factory=RAGConfig)
    rag_only: bool = False


