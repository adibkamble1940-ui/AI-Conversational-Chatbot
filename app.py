"""AI Conversational Chatbot — Streamlit + LangChain + Groq.

Upload a PDF/TXT/DOCX document and ask questions about it, or chat freely.
The Groq API key is read from the environment / .env and is never hard-coded.
"""

import os

import streamlit as st
from dotenv import load_dotenv

from document_loader import extract_text
from retrieval import chunk_text, retrieve

load_dotenv()

st.set_page_config(page_title="AI Conversational Chatbot", page_icon="🤖")
st.title("AI Conversational Chatbot")
st.caption("Streamlit · LangChain · Groq — chat, or ask questions about a document")


def get_llm():
    from langchain_groq import ChatGroq

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error("Set GROQ_API_KEY in your .env file (see .env.example).")
        st.stop()
    return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                    api_key=api_key, streaming=True)


if "messages" not in st.session_state:
    st.session_state.messages = []
if "chunks" not in st.session_state:
    st.session_state.chunks = []

uploaded = st.file_uploader("Upload a document (PDF, TXT or DOCX)",
                            type=["pdf", "txt", "docx"])
if uploaded is not None:
    text = extract_text(uploaded)
    st.session_state.chunks = chunk_text(text)
    st.success(f"Loaded {uploaded.name}: {len(st.session_state.chunks)} chunks")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask something…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    context = ""
    if st.session_state.chunks:
        context = "\n\n".join(retrieve(prompt, st.session_state.chunks))

    system = (
        "You are a helpful assistant. "
        + ("Answer using this document context when relevant:\n" + context
           if context else "Answer clearly and concisely.")
    )
    history = [{"role": "system", "content": system}] + st.session_state.messages

    llm = get_llm()
    with st.chat_message("assistant"):
        reply = st.write_stream(
            chunk.content for chunk in llm.stream(
                [(m["role"], m["content"]) for m in history]
            )
        )
    st.session_state.messages.append({"role": "assistant", "content": reply})
