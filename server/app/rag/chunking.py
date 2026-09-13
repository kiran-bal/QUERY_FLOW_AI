"""Split source text into overlapping word-window chunks.

Retrieval works on chunks, not whole documents: a 3,000-word manual has one
paragraph that answers a question, and scoring the whole document against the
query buries that paragraph under everything else. Overlap keeps a sentence
that straddles a boundary retrievable from either side.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    source_id: str
    index: int
    text: str


def chunk_text(text: str, *, size: int = 120, overlap: int = 30) -> list[str]:
    """Return word-window chunks of roughly ``size`` words with ``overlap`` words shared."""
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be in [0, size)")
    words = text.split()
    if not words:
        return []
    step = size - overlap
    chunks: list[str] = []
    for start in range(0, len(words), step):
        piece = words[start : start + size]
        chunks.append(" ".join(piece))
        if start + size >= len(words):
            break
    return chunks


def chunk_source(source_id: str, text: str, *, size: int = 120, overlap: int = 30) -> list[Chunk]:
    return [Chunk(source_id, i, t) for i, t in enumerate(chunk_text(text, size=size, overlap=overlap))]
