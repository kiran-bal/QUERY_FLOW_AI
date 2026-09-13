import numpy as np

from app.rag.embeddings import HashingEmbedder


def test_hashing_embedder_is_unit_norm_and_deterministic():
    e = HashingEmbedder(dim=256)
    v1 = e.embed(["hello world", "hello world", "something else"])
    assert np.allclose(np.linalg.norm(v1, axis=1), 1.0)
    assert np.allclose(v1[0], v1[1])
    assert v1[0] @ v1[2] < v1[0] @ v1[1]


def test_search_finds_the_right_source(store):
    hits = store.search("how long do refunds take", top_k=3).hits
    assert hits[0].source_id == "returns"
    assert hits[0].relevant
    assert hits[0].bm25_rank == 1


def test_exact_identifier_is_found_by_bm25(store):
    hits = store.search("WR-2210", top_k=2).hits
    assert hits[0].source_id == "warranty"
    assert hits[0].bm25_score > 0


def test_source_filter_and_delete(store):
    hits = store.search("refund", source_ids=["shipping"], top_k=3).hits
    assert all(h.source_id == "shipping" for h in hits)
    store.delete_source("returns")
    assert "returns" not in {s["id"] for s in store.list_sources()}
    assert all(h.source_id != "returns" for h in store.search("refund", top_k=5).hits)


def test_irrelevant_query_is_flagged(store):
    hits = store.search("quantum chromodynamics lattice", top_k=3).hits
    assert hits and not any(h.relevant for h in hits)


def test_modes_change_ranking_inputs(store):
    store.mode = "bm25"
    h = store.search("refund", top_k=1).hits[0]
    assert h.dense_score == 0.0 and h.bm25_score > 0
    store.mode = "dense"
    h = store.search("refund", top_k=1).hits[0]
    assert h.bm25_score == 0.0
    store.mode = "hybrid"


def test_per_source_cap(store):
    store.add_source({"id": "long", "type": "text", "title": "Refund refund",
                      "content": " ".join(["refund policy details"] * 200), "meta": {}})
    hits = store.search("refund", top_k=6).hits
    assert sum(h.source_id == "long" for h in hits) <= 2
