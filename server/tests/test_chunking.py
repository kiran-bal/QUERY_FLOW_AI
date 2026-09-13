import pytest

from app.rag.chunking import chunk_source, chunk_text


def test_short_text_is_one_chunk():
    assert chunk_text("a b c", size=10, overlap=2) == ["a b c"]


def test_overlap_shares_words():
    words = [f"w{i}" for i in range(25)]
    chunks = chunk_text(" ".join(words), size=10, overlap=3)
    assert chunks[0].split()[-3:] == chunks[1].split()[:3]
    assert " ".join(chunks[-1].split()[-1:]) == "w24"


def test_every_word_is_covered():
    words = [f"w{i}" for i in range(101)]
    chunks = chunk_text(" ".join(words), size=30, overlap=5)
    assert set(words) == {w for c in chunks for w in c.split()}


def test_bad_params():
    with pytest.raises(ValueError):
        chunk_text("x", size=0)
    with pytest.raises(ValueError):
        chunk_text("x", size=5, overlap=5)


def test_chunk_source_indexes():
    chunks = chunk_source("s1", " ".join(str(i) for i in range(50)), size=20, overlap=0)
    assert [c.index for c in chunks] == [0, 1, 2]
    assert all(c.source_id == "s1" for c in chunks)
