# 🤖 AI Conversational Chatbot

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat)
![Groq](https://img.shields.io/badge/Groq-LLM-orange?style=flat)

A multimodal conversational AI app that lets you **chat with your documents**. Upload a PDF, TXT or DOCX file and ask questions — answers are grounded in the document, streamed token-by-token, with conversation memory.

## ✨ Features
- 💬 Chat with a Groq-hosted LLM via LangChain
- 📄 Document Q&A over PDF / TXT / DOCX (chunking + retrieval)
- 🧠 Conversation memory across turns
- ⚡ Streaming responses in the browser
- 🎙️ Voice input support

## 🛠️ Tech Stack
Python · Streamlit · LangChain · Groq · PyPDF · python-docx

## ▶️ Run Locally
```bash
git clone https://github.com/adibkamble1940-ui/AI-Conversational-Chatbot.git
cd AI-Conversational-Chatbot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY
streamlit run app.py
```

> Never commit your real API key — `.env` is git-ignored.

## 👤 Author
**Aditya Kamble** — B.Tech, IIIT Delhi '26 · [LinkedIn](https://www.linkedin.com/in/aditya-kamble-2653223a8/) · [GitHub](https://github.com/adibkamble1940-ui)
