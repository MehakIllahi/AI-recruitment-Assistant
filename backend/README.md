# AI Recruitment Assistant — Backend

FastAPI backend for an AI-powered recruitment / ATS platform: resume parsing,
candidate scoring (rule-based + AI), semantic candidate search (FAISS),
a RAG-powered HR knowledge assistant (ChromaDB), interview scheduling, and
automated candidate email notifications.

## Features

- Resume upload & parsing (PDF/DOCX) with structured extraction
- Hybrid candidate scoring: skills, experience, education, AI-judged fit
- Semantic candidate search via FAISS
- **RAG HR Assistant** — ask natural-language questions about hiring policy
  and get answers grounded in your own HR documents (`/rag/ask`)
- Multi-LLM fallback (Groq → Gemini → OpenAI) so a single provider outage
  doesn't take down scoring or the assistant
- Interview scheduling with Google Calendar integration
- Automated selection/rejection emails
- Multi-agent LangGraph screening pipeline

## Requirements

- Python 3.11+
- An API key from at least one of: [Groq](https://console.groq.com),
  [Google AI Studio](https://aistudio.google.com) (Gemini), or
  [OpenAI](https://platform.openai.com)

## 1. Install

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Configure environment

```bash
cp .env.example .env
```

Open `.env` and fill in your keys. At minimum, set **one** LLM key
(`GROQ_API_KEY` is recommended — fast and free tier available).

## 3. Initialize the database

```bash
python create_tables.py
```

## 4. Load the RAG knowledge base

Start the server first (step 6), then run once:

```bash
curl -X POST http://127.0.0.1:8000/rag/load
```

This indexes the HR policy documents in `data/` into ChromaDB. Re-run it
any time you add or edit files in `data/`.

## 6. Run the server

```bash
uvicorn app:app --reload
```

The API is now available at `http://127.0.0.1:8000` and interactive docs
at `http://127.0.0.1:8000/docs`.

## Try the RAG assistant

```bash
curl -X POST http://127.0.0.1:8000/rag/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What is our interview process?"}'
```

## Project structure

```
backend/
├── app.py              # FastAPI entrypoint & route registration
├── ai/                 # FAISS candidate search + startup indexing
├── config/              # Database config
├── data/                # HR knowledge base source documents (RAG)
├── models/              # SQLAlchemy models
├── routes/              # API route definitions
├── schemas/              # Pydantic request/response schemas
├── services/             # Business logic (scoring, RAG, email, etc.)
├── templates/            # Email templates
└── uploads/              # Uploaded resumes (gitignored)
```

## Notes

- `chroma_db/`, `vector_db/`, and `recruitment.db` are generated at runtime
  and are gitignored — nothing to configure there.
- `uploads/` is where candidate resumes are stored after upload; it starts
  empty.
