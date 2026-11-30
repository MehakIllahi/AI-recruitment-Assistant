from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config.database import SessionLocal
from models.candidate import Candidate


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/candidates")
def get_candidates(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).order_by(Candidate.id.desc()).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "experience": c.experience,
            "score": c.score,
            "ai_status": c.ai_status,
            "decision":c.decision
        }
        for c in candidates
    ]


@router.get("/candidate/{candidate_id}")
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")

    return {
        "id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "phone": candidate.phone,
        "skills": candidate.skills,
        "experience": candidate.experience,
        "resume_text": candidate.resume_text,
        "score": candidate.score,
        "shortlisted": candidate.shortlisted,  
    }