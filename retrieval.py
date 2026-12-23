"""Small, dependency-free chunking and keyword retrieval helpers."""

import re
from collections import Counter


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        start += max(1, chunk_size - overlap)
    return chunks


def _tokens(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(query: str, chunks: list[str], top_k: int = 4) -> list[str]:
    query_tokens = _tokens(query)
    scored = []
    for chunk in chunks:
        overlap = sum((query_tokens & _tokens(chunk)).values())
        scored.append((overlap, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for score, chunk in scored[:top_k] if score > 0] or chunks[:top_k]
