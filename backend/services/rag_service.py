"""
Retrieval-Augmented Generation (RAG) service.

Knowledge base documents (HR policy / hiring guideline text files) are
chunked, embedded with a local sentence-transformer model, and stored in a
persistent ChromaDB collection. `ask()` retrieves the most relevant chunks
for a question and asks the LLM to answer strictly from that context, so
answers stay grounded in the company's own documents instead of the model's
general knowledge.
"""
import os
import chromadb

from services.embedding_service import get_embedding
from services.ai_client import call_ai

CHROMA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")
KNOWLEDGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(name="recruitment")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    """Split text into overlapping character chunks so retrieval can pull
    back a focused passage instead of an entire document."""
    text = text.strip()
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def load_documents():
    """(Re)build the knowledge base from every .txt file in data/."""
    existing = collection.get()
    if existing and existing.get("ids"):
        collection.delete(ids=existing["ids"])

    files = [f for f in os.listdir(KNOWLEDGE_DIR) if f.endswith(".txt")]

    ids, documents, embeddings, metadatas = [], [], [], []

    for file in files:
        path = os.path.join(KNOWLEDGE_DIR, file)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()

        for i, chunk in enumerate(_chunk_text(text)):
            ids.append(f"{file}-{i}")
            documents.append(chunk)
            embeddings.append(get_embedding(chunk))
            metadatas.append({"source": file})

    if ids:
        collection.add(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

    return {"files_loaded": files, "chunks_indexed": len(ids)}


def search(query: str, n_results: int = 6):
    """Return the raw chunks most relevant to `query`."""
    embedding = get_embedding(query)
    result = collection.query(query_embeddings=[embedding], n_results=n_results)

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]

    return [
        {"text": doc, "source": meta.get("source", "unknown")}
        for doc, meta in zip(documents, metadatas)
    ]


def ask(query: str, n_results: int = 6):
    """Full RAG: retrieve relevant context, then have the LLM answer using
    only that context. Falls back to raw retrieved passages if generation
    is unavailable."""
    matches = search(query, n_results=n_results)

    if not matches:
        return {
            "answer": "I couldn't find anything about that in the current HR knowledge base.",
            "sources": [],
        }

    context = "\n\n".join(f"[{m['source']}]\n{m['text']}" for m in matches)

    prompt = f"""You are the AI recruitment assistant for Teleperformance (TP),
the global digital business services company. You help candidates, HR staff,
and interviewers with questions about Teleperformance's hiring process,
recruitment policy, interview rounds, hiring guidelines, and general
questions about Teleperformance as a company.

Answer the question using ONLY the context below. If the context doesn't
contain the answer, say you don't have that information in the current
knowledge base — do not guess or invent details.

Context:
{context}

Question: {query}

Give a thorough, well-organized answer (use short paragraphs or bullet
points where that makes it clearer). Cover every relevant detail present in
the context above rather than a one-line summary, but stay strictly within
what the context supports."""

    try:
        answer = call_ai(prompt, temperature=0.2).strip()
    except Exception:
        # Graceful fallback: Groq, Gemini, and OpenAI are all unavailable,
        # just surface the retrieved text.
        answer = "\n\n".join(m["text"] for m in matches)

    sources = sorted({m["source"] for m in matches})
    return {"answer": answer, "sources": sources}
