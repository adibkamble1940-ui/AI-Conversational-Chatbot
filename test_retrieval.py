from retrieval import chunk_text, retrieve


def test_chunk_and_retrieve():
    chunks = chunk_text("Python is great. " * 50 + "LangChain builds LLM apps.")
    assert chunks
    results = retrieve("LangChain LLM", chunks)
    assert any("LangChain" in chunk for chunk in results)
