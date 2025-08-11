from fastapi import FastAPI
from app.services.llm.registry import LLMRegistry
from app.rag.store.memory_store import InMemoryDocStore


def init_dependencies(app: FastAPI) -> None:
    # Initialize global singletons on app state
    app.state.llm_registry = LLMRegistry()
    app.state.doc_store = InMemoryDocStore()


def get_llm_registry(app: FastAPI) -> LLMRegistry:
    return app.state.llm_registry


def get_doc_store(app: FastAPI) -> InMemoryDocStore:
    return app.state.doc_store



