"""Retrieval step used by the chat endpoint."""

from __future__ import annotations

import logging
import time
from typing import Any

from pydantic import BaseModel

from app.rag.inventory_index import InventoryIndexer
from app.rag.store.hybrid_store import HybridDocStore

logger = logging.getLogger(__name__)


class RetrievalMetrics(BaseModel):
    started_at_ms: float
    duration_ms: float
    num_candidates: int
    num_selected: int
    num_relevant: int
    bm25_ms: float = 0.0
    dense_ms: float = 0.0
    backend: str = ""
    inventory_reindexed: bool = False


class RetrievalResult(BaseModel):
    contexts: list[dict[str, Any]]
    metrics: RetrievalMetrics

    @property
    def has_relevant_context(self) -> bool:
        return any(c.get("relevant") for c in self.contexts)


def _load_inventory_items() -> list[Any]:
    try:
        from app.database.database import get_db
        from app.database.models import InventoryItem

        db = next(get_db())
        try:
            return db.query(InventoryItem).all()
        finally:
            db.close()
    except Exception as exc:  # database optional in tests / eval
        logger.warning("inventory unavailable for retrieval: %s", exc)
        return []


async def run_retrieval(
    doc_store: HybridDocStore,
    request,
    *,
    indexer: InventoryIndexer | None = None,
    include_inventory: bool = True,
) -> RetrievalResult:
    t0 = time.perf_counter()
    rag = getattr(request, "rag", None)
    enabled = getattr(rag, "enabled", True)
    top_k = getattr(rag, "top_k", 5)
    source_ids = getattr(rag, "source_ids", None) or None

    if not enabled or not request.messages:
        return RetrievalResult(contexts=[], metrics=RetrievalMetrics(
            started_at_ms=0.0, duration_ms=0.0, num_candidates=0, num_selected=0, num_relevant=0,
            backend=doc_store.embedder.name))

    reindexed = False
    if include_inventory and indexer is not None:
        reindexed = indexer.sync(_load_inventory_items())

    query = request.messages[-1].content
    result = doc_store.search(query, source_ids=source_ids, top_k=top_k)
    contexts = [h.to_context() for h in result.hits if h.relevant]
    duration_ms = (time.perf_counter() - t0) * 1000.0
    return RetrievalResult(
        contexts=contexts,
        metrics=RetrievalMetrics(
            started_at_ms=0.0, duration_ms=duration_ms, num_candidates=result.num_candidates,
            num_selected=len(result.hits), num_relevant=len(contexts), bm25_ms=result.bm25_ms,
            dense_ms=result.dense_ms, backend=result.backend, inventory_reindexed=reindexed,
        ),
    )
