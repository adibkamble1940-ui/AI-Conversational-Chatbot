# AI Conversational Chatbot

A Streamlit chatbot built with LangChain and Groq. It can answer questions
from uploaded PDF, TXT and DOCX documents, keep conversation context, and
stream responses in the browser.

## Features
- Chat with a Groq-hosted LLM through LangChain
- Upload PDF / TXT / DOCX and ask questions about the document
- Document chunking with simple keyword retrieval over the chunks
- Conversation memory in the Streamlit session
- Streaming responses
- Optional voice input transcription hook (see `app.py`)

## Tech stack
Python, Streamlit, LangChain, Groq, PyPDF, python-docx

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY
streamlit run app.py
```

Never commit your real API key. `.env` is git-ignored.

## Author
Aditya Kamble — B.Tech, IIIT Delhi
