"""AI Conversational Chatbot — Streamlit + LangChain-Groq.

Chat generally, or upload a PDF/TXT/DOCX document and ask questions about
it. Relevant passages are selected with the keyword-overlap retrieval in
``retrieval.py`` and supplied to the model as context.

The Groq API key is read from the ``GROQ_API_KEY`` environment variable.
On a public demo without a server-side key, visitors can enter their own
key in the sidebar; it is used only for that browser session.
Default model: openai/gpt-oss-20b (override with GROQ_MODEL).
"""

import os

import streamlit as st
from dotenv import load_dotenv

from document_loader import extract_text
from retrieval import chunk_text, retrieve

load_dotenv()

st.set_page_config(page_title="AI Conversational Chatbot", page_icon="💬")
st.title("AI Conversational Chatbot")
st.caption("Streamlit · LangChain-Groq (openai/gpt-oss-20b) · document Q&A with keyword retrieval")

with st.sidebar:
    st.header("Settings")
    user_api_key = st.text_input(
        "Your Groq API key (optional)",
        type="password",
        help="Leave blank if the server already has GROQ_API_KEY set. "
        "A key entered here is kept in this session only and is not stored "
        "by this app.",
    )
    if st.button("Clear chat"):
        st.session_state.messages = []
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
chunks = []
if uploaded is not None:
    try:
        text = extract_text(uploaded)
    except Exception as exc:
        st.error(f"Could not read that document: {exc}")
        text = ""
    chunks = chunk_text(text)
    if chunks:
        st.success(f"Indexed '{uploaded.name}' into {len(chunks)} chunk(s). Ask away!")
    elif text is not None:
        st.warning("No readable text was found in that document.")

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
    context = "\n\n".join(retrieve(prompt, chunks)) if chunks else ""
    system = "You are a helpful assistant."
    if context:
        system += (
            " Answer using the document context below when it is relevant; "
            "if the context does not contain the answer, say so.\n\n"
            f"Context:\n{context}"
        )
    history = [{"role": "system", "content": system}] + st.session_state.messages
    with st.chat_message("assistant"):
        try:
            reply = get_llm().invoke(history).content
        except Exception as exc:
            reply = f"Sorry — the model request failed: {exc}"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
