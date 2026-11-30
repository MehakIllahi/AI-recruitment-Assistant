from config.database import SessionLocal
from models.candidate import Candidate

from ai.embedding import create_embedding
from ai.vector_store import (
    add_candidate,
    index,
    candidate_ids
)


def load_candidates():

    print("\nLoading candidates into FAISS...")

    db = SessionLocal()

    # Clear existing FAISS index
    index.reset()

    candidate_ids.clear()

    candidates = db.query(Candidate).all()

    for candidate in candidates:

        if not candidate.resume_text:
            continue

        embedding = create_embedding(candidate.resume_text)

        add_candidate(candidate.id, embedding)

    db.close()

    print(f"Loaded {len(candidate_ids)} candidates into FAISS.\n")