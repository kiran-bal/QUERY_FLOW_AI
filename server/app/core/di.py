from fastapi import FastAPI

from app.rag.inventory_index import InventoryIndexer
from app.rag.store.hybrid_store import HybridDocStore
from app.services.llm.registry import LLMRegistry


def init_dependencies(app: FastAPI) -> None:
    # Initialise global singletons on app state
    app.state.llm_registry = LLMRegistry()
    app.state.doc_store = HybridDocStore()
    app.state.inventory_indexer = InventoryIndexer(app.state.doc_store)


def get_llm_registry(app: FastAPI) -> LLMRegistry:
    return app.state.llm_registry


def get_doc_store(app: FastAPI) -> HybridDocStore:
    return app.state.doc_store


def get_inventory_indexer(app: FastAPI) -> InventoryIndexer:
    return app.state.inventory_indexer
