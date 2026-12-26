"""AI Conversational Chatbot — Streamlit + LangChain-Groq.

Upload a PDF/TXT/DOCX document and ask questions about it. When a document
is uploaded, its chunks are ALWAYS included as context in every request:
retrieved (most relevant) chunks first, then the remaining chunks in order,
up to a character budget. Chunks are kept in session state so context
survives Streamlit reruns.
Default model: openai/gpt-oss-20b (override with GROQ_MODEL).
"""

import os

import streamlit as st
from dotenv import load_dotenv

from document_loader import extract_text
from retrieval import chunk_text, retrieve

load_dotenv()

CONTEXT_BUDGET = 12000  # characters of document context per request

st.set_page_config(page_title="AI Conversational Chatbot", page_icon="💬")
st.title("AI Conversational Chatbot")
st.caption("Streamlit · LangChain-Groq (openai/gpt-oss-20b) · document Q&A")

with st.sidebar:
    st.header("Settings")
    user_api_key = st.text_input(
        "Your Groq API key (optional)",
        type="password",
        help="Leave blank if the server already has GROQ_API_KEY set. "
        "A key entered here is kept in this session only.",
    )
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()
    if st.button("Remove document"):
        st.session_state.pop("doc_chunks", None)
        st.session_state.pop("doc_name", None)
        st.rerun()
    st.caption("Upload a PDF, TXT or DOCX file to ground answers in it, "
               "or just chat without a document.")


def get_llm():
    from langchain_groq import ChatGroq

    api_key = user_api_key.strip() or os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error(
            "No Groq API key available. Set GROQ_API_KEY in your .env "
            "file (see .env.example), or enter your own key in the sidebar."
        )
        st.stop()
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        api_key=api_key,
        temperature=0.3,
    )


uploaded = st.file_uploader("Upload a document (PDF, TXT, DOCX)", type=["pdf", "txt", "docx"])
if uploaded is not None:
    doc_id = f"{uploaded.name}:{uploaded.size}"
    if st.session_state.get("doc_id") != doc_id:
        try:
            text = extract_text(uploaded)
        except Exception as exc:
            st.error(f"Could not read that document: {exc}")
            text = ""
        st.session_state.doc_chunks = chunk_text(text)
        st.session_state.doc_name = uploaded.name
        st.session_state.doc_id = doc_id

chunks = st.session_state.get("doc_chunks") or []
if chunks:
    st.success(
        f"Document '{st.session_state.get('doc_name', 'uploaded')}' loaded: "
        f"{len(chunks)} chunk(s). Its contents are included in every answer."
    )


def build_context(prompt):
    """Always include uploaded chunks: relevant first, then the rest."""
    if not chunks:
        return ""
    ordered = list(retrieve(prompt, chunks, k=len(chunks)))
    for chunk in chunks:  # safety net: never drop a chunk silently
        if chunk not in ordered:
            ordered.append(chunk)
    parts, total = [], 0
    for chunk in ordered:
        if total + len(chunk) > CONTEXT_BUDGET and parts:
            break
        parts.append(chunk)
        total += len(chunk)
    return "\n\n".join(parts)


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask something…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    context = build_context(prompt)
    system = "You are a helpful assistant."
    if context:
        system += (
            " The user has uploaded a document, reproduced below. Always "
            "answer using this document when the question relates to it; "
            "quote or summarise the relevant parts. Only say the document "
            "does not cover something after checking the full text below."
            f"\n\n--- Uploaded document: {st.session_state.get('doc_name', '')} ---"
            f"\n{context}\n--- End of document ---"
        )
    history = [{"role": "system", "content": system}] + st.session_state.messages
    with st.chat_message("assistant"):
        try:
            reply = get_llm().invoke(history).content
        except Exception as exc:
            reply = f"Sorry — the model request failed: {exc}"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
