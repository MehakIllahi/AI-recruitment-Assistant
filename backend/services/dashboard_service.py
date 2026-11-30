from sqlalchemy.orm import Session
from models.candidate import Candidate


def get_dashboard_stats(db: Session):
    return {
        "total": db.query(Candidate).count(),
        "shortlisted": db.query(Candidate)
            .filter(Candidate.ai_status == "Shortlisted")
            .count(),
        "rejected": db.query(Candidate)
            .filter(Candidate.ai_status == "Rejected")
            .count(),
        "hr_review": db.query(Candidate)
            .filter(Candidate.ai_status == "HR Review")
            .count(),
    }


def get_pipeline(db: Session):
    return {
        "Applied": db.query(Candidate).count(),
        "Shortlisted": db.query(Candidate)
            .filter(Candidate.ai_status == "Shortlisted")
            .count(),
        "HR Review": db.query(Candidate)
            .filter(Candidate.ai_status == "HR Review")
            .count(),
        "Rejected": db.query(Candidate)
            .filter(Candidate.ai_status == "Rejected")
            .count(),
    }


def get_top_candidates(db: Session):
    candidates = (
        db.query(Candidate)
        .order_by(Candidate.score.desc())
        .limit(10)
        .all()
    )

    return [
        {
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "score": c.score,
            "ai_status": c.ai_status,
            "experience": c.experience,
            "skills": c.skills,
        }
        for c in candidates
    ]