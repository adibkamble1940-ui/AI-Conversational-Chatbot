# AI Conversational Chatbot


![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat)
![Groq](https://img.shields.io/badge/Groq-LLM-orange?style=flat)

A Streamlit chat app that talks to a Groq-hosted large language model through LangChain. You can chat generally, or upload a **PDF, TXT or DOCX** document and ask questions about it: the app extracts the text, splits it into chunks, picks the chunks most relevant to your question, and passes them to the model as context.

> **Honest scope:** retrieval here is lightweight keyword-overlap ranking implemented in [`retrieval.py`](retrieval.py) — there is no embedding model or vector database. Replies are returned in full rather than streamed token by token, and conversation history lives in the Streamlit session (it is not saved to a database).

## Features

- Chat with a Groq-hosted LLM via `langchain-groq` (default model: `llama-3.3-70b-versatile`, overridable with `GROQ_MODEL`)
- Document Q&A over PDF / TXT / DOCX uploads
- Session conversation history, with a **Clear chat** button in the sidebar
- Bring-your-own-key support: on a deployment without a server-side key, visitors can paste their own Groq API key in the sidebar (used for that session only, not stored by the app)
- Friendly error messages for unreadable documents, missing keys and failed model requests

## How it works

1. [`document_loader.py`](document_loader.py) extracts text — `pypdf` for PDF, `python-docx` for DOCX, UTF-8 decoding for TXT.
2. [`retrieval.py`](retrieval.py) splits the text into chunks of about 800 characters with 100 characters of overlap.
3. For each question, chunks are scored by keyword overlap with the question and the top 4 are added to the system prompt as context, with an instruction to say so if the context does not contain the answer.
4. [`app.py`](app.py) sends the system prompt plus the session history to the model and displays the reply.

## Project structure

```text
AI-Conversational-Chatbot/
├── app.py               # Streamlit UI and chat flow
├── document_loader.py   # PDF / TXT / DOCX text extraction
├── retrieval.py         # Chunking + keyword-overlap retrieval
├── requirements.txt     # Python dependencies
├── Dockerfile           # Container image (e.g. for Hugging Face Spaces)
└── .env.example         # Example environment configuration
```

## Run locally

Prerequisites: Python 3.10+ and a [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/adityabkamble/AI-Conversational-Chatbot.git
cd AI-Conversational-Chatbot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then set GROQ_API_KEY in .env
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

### Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | Yes, unless visitors enter their own key in the sidebar | Authenticates requests to Groq |
| `GROQ_MODEL` | No | Overrides the default model (`llama-3.3-70b-versatile`) |

Never commit a real `.env` file or API key.

## Deployment

The included `Dockerfile` runs the app on port 8501, which suits container hosts such as Hugging Face Spaces (Docker SDK):

```bash
docker build -t ai-conversational-chatbot .
docker run --rm -p 8501:8501 -e GROQ_API_KEY=your_key_here ai-conversational-chatbot
```

On a public deployment you can either set `GROQ_API_KEY` as a server secret, or leave it unset and let each visitor enter their own key in the sidebar. Note that a static host such as Netlify cannot run this app, because it needs a Python server process.

## Limitations and possible improvements

- Keyword retrieval can miss passages that use different wording from the question; embeddings plus a vector store would improve recall.
- Only one document is indexed at a time, and it is re-processed on each interaction.
- Scanned/image-only PDFs contain no extractable text, so they will report that no readable text was found.
- There is no authentication, rate limiting or persistent storage, so treat this as a learning/portfolio project rather than a production service.

## Author

Built by [Aditya Kamble](https://github.com/adityabkamble).
**▶ Live demo:** https://adityabkamble-ai-chatbot.streamlit.app/ — bring your own Groq API key in the sidebar.
> **Model update:** the default Groq model is now `openai/gpt-oss-20b` (the previous default was deprecated). Override it with `GROQ_MODEL` if needed.
