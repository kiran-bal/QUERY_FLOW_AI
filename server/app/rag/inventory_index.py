"""Keep the inventory table indexed as retrievable sources.

Previously every inventory row was pasted into the prompt on every request,
which does not scale past a few dozen items and drowns the actual documents.
Now each item is a small source in the same hybrid index, refreshed only when
the table's fingerprint (row count + latest timestamp) changes.
"""

from __future__ import annotations

from typing import Any

from app.rag.store.hybrid_store import HybridDocStore

INVENTORY_PREFIX = "inventory:"


def item_to_source(item: Any) -> dict:
    text = (
        f"Item: {item.name}. Price: ₹{item.price}. Quantity in stock: {item.quantity}. "
        f"Category: {item.category or 'n/a'}. SKU: {item.sku or 'n/a'}. "
        f"Description: {item.description or 'no description'}."
    )
    return {
        "id": f"{INVENTORY_PREFIX}{item.id}",
        "type": "inventory",
        "title": item.name,
        "content": text,
        "meta": {"source": "inventory", "item_id": item.id, "price": item.price,
                 "quantity": item.quantity, "category": item.category, "sku": item.sku},
    }


class InventoryIndexer:
    def __init__(self, store: HybridDocStore) -> None:
        self.store = store
        self._fingerprint: tuple | None = None

    @staticmethod
    def fingerprint(items: list[Any]) -> tuple:
        stamps = [(i.updated_at or i.created_at) for i in items]
        latest = max((s for s in stamps if s is not None), default=None)
        return (len(items), str(latest), sum(i.quantity for i in items))

    def sync(self, items: list[Any]) -> bool:
        """Re-index if the table changed. Returns True when a rebuild happened."""
        fp = self.fingerprint(items)
        if fp == self._fingerprint:
            return False
        self.store.delete_where(lambda s: s["id"].startswith(INVENTORY_PREFIX))
        self.store.add_sources([item_to_source(i) for i in items])
        self._fingerprint = fp
        return True
