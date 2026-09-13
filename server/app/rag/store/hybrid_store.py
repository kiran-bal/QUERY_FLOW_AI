"""In-memory hybrid retriever: BM25 + dense embeddings fused with reciprocal rank fusion.

Why hybrid: BM25 nails exact identifiers (SKUs, part numbers, error codes) that
embedding models blur; embeddings catch paraphrases that share no tokens.
RRF combines the two rankings without having to calibrate their score scales.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from app.rag.bm25 import BM25
from app.rag.chunking import Chunk, chunk_source
from app.rag.embeddings import Embedder, build_embedder


@dataclass
class SearchHit:
    source_id: str
    title: str
    chunk_index: int
    snippet: str
    score: float
    bm25_score: float
    dense_score: float
    bm25_rank: int | None
    dense_rank: int | None
    relevant: bool
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_context(self) -> dict[str, Any]:
        return {
            "source_id": self.source_id,
            "source": self.metadata.get("source", "document"),
            "title": self.title,
            "snippet": self.snippet,
            "score": round(self.score, 5),
            "relevant": self.relevant,
            "metadata": {
                **self.metadata,
                "chunk_index": self.chunk_index,
                "bm25_score": round(self.bm25_score, 4),
                "dense_score": round(self.dense_score, 4),
                "bm25_rank": self.bm25_rank,
                "dense_rank": self.dense_rank,
            },
        }


@dataclass
class SearchResult:
    hits: list[SearchHit]
    num_candidates: int
    bm25_ms: float
    dense_ms: float
    backend: str


class HybridDocStore:
    """Sources in, ranked chunks out. Thread-safe; the index is rebuilt on every write."""

    def __init__(
        self,
        embedder: Embedder | None = None,
        *,
        chunk_size: int = 120,
        chunk_overlap: int = 30,
        rrf_k: int = 60,
        dense_relevance_floor: float = 0.30,
        mode: str = "hybrid",
    ) -> None:
        self.embedder = embedder or build_embedder()
        self.chunk_size, self.chunk_overlap = chunk_size, chunk_overlap
        self.rrf_k = rrf_k
        self.dense_relevance_floor = dense_relevance_floor
        self.mode = mode  # hybrid | bm25 | dense
        self._sources: dict[str, dict] = {}
        self._chunks: list[Chunk] = []
        self._bm25: BM25 | None = None
        self._matrix: np.ndarray | None = None
        self._lock = threading.RLock()

    # --- source management (same interface the routes already use) ----------

    def add_source(self, source: dict) -> None:
        with self._lock:
            self._sources[source["id"]] = source
            self._rebuild()

    def add_sources(self, sources: list[dict]) -> None:
        with self._lock:
            for s in sources:
                self._sources[s["id"]] = s
            self._rebuild()

    def delete_source(self, source_id: str) -> None:
        with self._lock:
            if self._sources.pop(source_id, None) is not None:
                self._rebuild()

    def delete_where(self, predicate) -> int:
        with self._lock:
            doomed = [sid for sid, s in self._sources.items() if predicate(s)]
            for sid in doomed:
                self._sources.pop(sid)
            if doomed:
                self._rebuild()
            return len(doomed)

    def list_sources(self) -> list[dict]:
        with self._lock:
            return [{k: v for k, v in s.items() if k != "content"} | {"chars": len(s.get("content", ""))}
                    for s in self._sources.values()]

    @property
    def num_chunks(self) -> int:
        return len(self._chunks)

    def _rebuild(self) -> None:
        chunks: list[Chunk] = []
        for s in self._sources.values():
            text = f"{s.get('title', '')}\n{s.get('content', '')}".strip()
            chunks.extend(chunk_source(s["id"], text, size=self.chunk_size, overlap=self.chunk_overlap))
        self._chunks = chunks
        texts = [c.text for c in chunks]
        self._bm25 = BM25(texts) if texts else None
        self._matrix = self.embedder.embed(texts) if texts else None

    # --- search ---------------------------------------------------------------

    def search(self, query: str, source_ids: list[str] | None = None, top_k: int = 5) -> SearchResult:
        with self._lock:
            if not self._chunks or not query.strip():
                return SearchResult([], 0, 0.0, 0.0, self.embedder.name)
            allowed = [i for i, c in enumerate(self._chunks) if not source_ids or c.source_id in source_ids]
            if not allowed:
                return SearchResult([], 0, 0.0, 0.0, self.embedder.name)

            t0 = time.perf_counter()
            bm25_all = self._bm25.score(query) if self.mode != "dense" else [0.0] * len(self._chunks)
            bm25_ms = (time.perf_counter() - t0) * 1000

            t0 = time.perf_counter()
            if self.mode != "bm25":
                q = self.embedder.embed([query])[0]
                dense_all = (self._matrix @ q).tolist()
            else:
                dense_all = [0.0] * len(self._chunks)
            dense_ms = (time.perf_counter() - t0) * 1000

            bm25_order = sorted(allowed, key=lambda i: -bm25_all[i])
            dense_order = sorted(allowed, key=lambda i: -dense_all[i])
            bm25_rank = {i: r for r, i in enumerate(bm25_order, 1) if bm25_all[i] > 0}
            dense_rank = {i: r for r, i in enumerate(dense_order, 1)}

            fused: dict[int, float] = {}
            if self.mode in ("hybrid", "bm25"):
                for i, r in bm25_rank.items():
                    fused[i] = fused.get(i, 0.0) + 1.0 / (self.rrf_k + r)
            if self.mode in ("hybrid", "dense"):
                for i, r in dense_rank.items():
                    fused[i] = fused.get(i, 0.0) + 1.0 / (self.rrf_k + r)

            ranked = sorted(fused.items(), key=lambda kv: -kv[1])
            hits: list[SearchHit] = []
            seen_sources: dict[str, int] = {}
            for i, score in ranked:
                c = self._chunks[i]
                # At most two chunks per source so one long document cannot crowd out the rest.
                if seen_sources.get(c.source_id, 0) >= 2:
                    continue
                seen_sources[c.source_id] = seen_sources.get(c.source_id, 0) + 1
                src = self._sources[c.source_id]
                relevant = bm25_all[i] > 0 or dense_all[i] >= self.dense_relevance_floor
                hits.append(SearchHit(
                    source_id=c.source_id, title=src.get("title", ""), chunk_index=c.index,
                    snippet=c.text, score=score, bm25_score=bm25_all[i], dense_score=float(dense_all[i]),
                    bm25_rank=bm25_rank.get(i), dense_rank=dense_rank.get(i), relevant=relevant,
                    metadata=dict(src.get("meta") or {}),
                ))
                if len(hits) >= top_k:
                    break
            return SearchResult(hits, len(allowed), bm25_ms, dense_ms, self.embedder.name)
