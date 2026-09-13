from app.rag.bm25 import BM25, tokenize


def test_tokenize_lowercases_keeps_alnum_and_drops_stopwords():
    assert tokenize("Part WR-2210 isn't cheap!") == ["part", "wr", "2210", "isn't", "cheap"]
    assert tokenize("what is the capital of Mongolia") == ["capital", "mongolia"]
    assert tokenize("the end", drop_stopwords=False) == ["the", "end"]


def test_exact_term_ranks_first():
    docs = ["the warranty covers laptops", "shipping is fast", "part number WR-2210 extended cover"]
    scores = BM25(docs).score("WR-2210")
    assert scores.index(max(scores)) == 2
    assert scores[1] == 0.0


def test_empty_corpus_is_safe():
    assert BM25([]).score("anything") == []
