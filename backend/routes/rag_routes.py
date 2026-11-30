from fastapi import APIRouter
from pydantic import BaseModel

from services.rag_service import load_documents, ask

router = APIRouter(prefix="/rag", tags=["RAG"])


class AskRequest(BaseModel):
    query: str


@router.post("/load")
def load():
    """(Re)index every document in data/ into the vector store."""
    result = load_documents()
    return {"message": "Knowledge base loaded", **result}


@router.post("/ask")
def rag_ask(payload: AskRequest):
    """Ask a natural-language question and get an AI-generated answer
    grounded in the HR knowledge base, plus the sources used."""
    return ask(payload.query)
