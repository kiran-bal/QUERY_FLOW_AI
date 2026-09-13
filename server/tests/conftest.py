import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("EMBEDDING_BACKEND", "hashing")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")


@pytest.fixture
def store():
    from app.rag.embeddings import HashingEmbedder
    from app.rag.store.hybrid_store import HybridDocStore

    s = HybridDocStore(HashingEmbedder(), chunk_size=40, chunk_overlap=10)
    s.add_sources([
        {"id": "returns", "type": "text", "title": "Returns policy",
         "content": "Items can be returned within 30 days of delivery for a full refund. "
                    "Refunds are issued to the original payment method within 5 business days. "
                    "Opened software and gift cards are not eligible for return.", "meta": {}},
        {"id": "shipping", "type": "text", "title": "Shipping",
         "content": "Standard shipping takes 3 to 5 business days. Express shipping is delivered next day "
                    "for orders placed before 2pm. We ship to all states except for hazardous items.", "meta": {}},
        {"id": "warranty", "type": "text", "title": "Warranty",
         "content": "All electronics carry a 12 month manufacturer warranty. Part number WR-2210 is the "
                    "extended cover for laptops and adds 24 months.", "meta": {}},
    ])
    return s
