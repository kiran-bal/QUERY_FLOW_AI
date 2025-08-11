from __future__ import annotations

from typing import Dict, List


class InMemoryDocStore:
    def __init__(self) -> None:
        self._sources: Dict[str, dict] = {}

    def add_source(self, source: dict) -> None:
        self._sources[source["id"]] = source

    def delete_source(self, source_id: str) -> None:
        self._sources.pop(source_id, None)

    def list_sources(self) -> List[dict]:
        return list(self._sources.values())

    def search(self, query: str, source_ids: List[str] | None, top_k: int) -> List[dict]:
        # Very simple keyword scoring
        query_lower = query.lower()
        candidates = []
        for source in self._sources.values():
            if source_ids and source["id"] not in source_ids:
                continue
            content = source.get("content", "")
            title = source.get("title", "")
            text = f"{title}\n{content}".lower()
            score = text.count(query_lower) if query_lower else 0
            snippet = content[:280].replace("\n", " ")
            candidates.append({
                "source_id": source["id"],
                "title": title,
                "score": score,
                "snippet": snippet,
            })
        candidates.sort(key=lambda x: x["score"], reverse=True)
        return candidates[:top_k]



