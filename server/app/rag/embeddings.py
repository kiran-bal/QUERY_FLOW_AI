"""Pluggable text embedders.

``hashing`` needs no model and no network: it hashes word and character
n-grams into a fixed-size vector. It is a weak semantic model but a decent
lexical one, and it lets the service start and be tested anywhere.
``sentence-transformers`` and ``ollama`` give real semantic similarity and are
selected with ``EMBEDDING_BACKEND``.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
from typing import Protocol

import numpy as np

WORD_RE = re.compile(r"[a-z0-9]+")


class Embedder(Protocol):
    name: str
    dim: int

    def embed(self, texts: list[str]) -> np.ndarray:  # (n, dim), L2-normalised
        ...


class HashingEmbedder:
    name = "hashing"

    def __init__(self, dim: int = 1024, char_ngram: tuple[int, int] = (3, 5)) -> None:
        self.dim = dim
        self.char_ngram = char_ngram

    def _features(self, text: str) -> list[str]:
        words = WORD_RE.findall(text.lower())
        feats = list(words)
        feats += [f"{a}_{b}" for a, b in zip(words, words[1:], strict=False)]
        joined = " ".join(words)
        lo, hi = self.char_ngram
        for n in range(lo, hi + 1):
            feats += [f"c:{joined[i:i + n]}" for i in range(max(0, len(joined) - n + 1))]
        return feats

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, text in enumerate(texts):
            for f in self._features(text):
                h = int.from_bytes(hashlib.blake2b(f.encode(), digest_size=8).digest(), "little")
                sign = 1.0 if (h >> 63) else -1.0
                out[row, h % self.dim] += sign * (1.0 / math.sqrt(1 + f.count("_")))
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.clip(norms, 1e-9, None)


class SentenceTransformerEmbedder:
    name = "sentence-transformers"

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        from sentence_transformers import SentenceTransformer  # optional dependency

        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
        self.dim = int(self.model.get_sentence_embedding_dimension())

    def embed(self, texts: list[str]) -> np.ndarray:
        return np.asarray(
            self.model.encode(texts, normalize_embeddings=True, batch_size=64, show_progress_bar=False),
            dtype=np.float32,
        )


class OllamaEmbedder:
    name = "ollama"

    def __init__(self, model_name: str = "nomic-embed-text", base_url: str | None = None) -> None:
        import httpx

        self.model_name = model_name
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self._client = httpx.Client(timeout=60.0)
        self.dim = len(self.embed(["probe"])[0])

    def embed(self, texts: list[str]) -> np.ndarray:
        r = self._client.post(f"{self.base_url}/api/embed", json={"model": self.model_name, "input": texts})
        r.raise_for_status()
        vecs = np.asarray(r.json()["embeddings"], dtype=np.float32)
        return vecs / np.clip(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-9, None)


def build_embedder(backend: str | None = None, model_name: str | None = None) -> Embedder:
    backend = (backend or os.getenv("EMBEDDING_BACKEND", "hashing")).lower()
    model_name = model_name or os.getenv("EMBEDDING_MODEL") or None
    if backend == "hashing":
        return HashingEmbedder()
    if backend in ("sentence-transformers", "st"):
        return SentenceTransformerEmbedder(model_name or "sentence-transformers/all-MiniLM-L6-v2")
    if backend == "ollama":
        return OllamaEmbedder(model_name or "nomic-embed-text")
    raise ValueError(f"unknown EMBEDDING_BACKEND '{backend}'")
