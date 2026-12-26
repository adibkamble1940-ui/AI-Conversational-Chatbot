"""Small, dependency-free chunking and keyword retrieval helpers."""

import re
from collections import Counter


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    text = re.sub(r"\s+", " ", text or "").strip()
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        if start + chunk_size >= len(text):
            break
        start += max(1, chunk_size - overlap)
    return chunks


def _tokens(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(query: str, chunks: list[str], top_k: int = 4, k: int | None = None) -> list[str]:
    """Return chunks ranked by keyword overlap.

    When top_k/k covers every chunk, ALL chunks are returned (zero-overlap
    chunks last, in document order) so uploaded content is never dropped.
    """
    limit = k if k is not None else top_k
    if not chunks:
        return []
    query_tokens = _tokens(query)
    scored = []
    for index, chunk in enumerate(chunks):
        overlap = sum((query_tokens & _tokens(chunk)).values())
        scored.append((-overlap, index, chunk))
    scored.sort(key=lambda item: (item[0], item[1]))
    return [chunk for _, _, chunk in scored[:limit]]
