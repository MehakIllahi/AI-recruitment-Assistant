from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config.database import SessionLocal
from models.candidate import Candidate

from services.analysis_service import generate_analysis

router = APIRouter(
    prefix="/analysis",
    tags=["AI Analysis"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/{candidate_id}")
def analyze_candidate(
    candidate_id: int,
    jd: str,
    db: Session = Depends(get_db),
):
    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # ------------------------------------------------------------------
    # Use the scores ALREADY saved during screening (matcher.py).
    # Do NOT recalculate anything here — analysis only explains the score.
    # ------------------------------------------------------------------
    faiss_score = candidate.faiss_score or 0
    skills_score = candidate.skills_score or 0
    experience_score = candidate.experience_score or 0
    education_score = candidate.education_score or 0
    resume_score = candidate.resume_score or 0
    ai_score = candidate.ai_score or 0
    overall_score = candidate.overall_score or 0

    score_breakdown = {
        "faiss": faiss_score,
        "skills": skills_score,
        "experience": experience_score,
        "education": education_score,
        "resume": resume_score,
        "ai": ai_score,
        "final": overall_score,
    }

    # Generate AI explanation/recommendation text (does not touch the score)
    ai = generate_analysis(candidate, jd, score_breakdown)

    # Save AI analysis text fields
    candidate.analysis = ai.get("summary", "")
    candidate.recommendation = ai.get("recommendation", "")
    candidate.strengths = ", ".join(ai.get("strengths", []) or [])
    candidate.weaknesses = ", ".join(ai.get("weaknesses", []) or [])
    candidate.missing_skills = ", ".join(ai.get("missing_skills", []) or [])

    candidate.score_reason = ai.get("score_reason", "")
    candidate.faiss_analysis = ai.get("faiss_analysis", "")
    candidate.skills_analysis = ai.get("skills_analysis", "")
    candidate.experience_analysis = ai.get("experience_analysis", "")
    candidate.education_analysis = ai.get("education_analysis", "")
    candidate.resume_feedback = ai.get("resume_feedback", "")
    candidate.matching_skills = ", ".join(ai.get("matching_skills", []) or [])

    # Status is derived from the EXISTING overall_score, never recomputed here
    if overall_score >= 70:
        candidate.ai_status = "Shortlisted"
        candidate.shortlisted = True
    elif overall_score >= 50:
        candidate.ai_status = "HR Review"
        candidate.shortlisted = False
    else:
        candidate.ai_status = "Rejected"
        candidate.shortlisted = False

    db.commit()

    return {
        "candidate": candidate.name,
        "overall_score": overall_score,
        "ai_score": ai_score,
        "recommendation": ai.get("recommendation"),
        "score_breakdown": score_breakdown,
        "score_reason": ai.get("score_reason"),
        "faiss_analysis": ai.get("faiss_analysis"),
        "skills_analysis": ai.get("skills_analysis"),
        "experience_analysis": ai.get("experience_analysis"),
        "education_analysis": ai.get("education_analysis"),
        "resume_feedback": ai.get("resume_feedback"),
        "strengths": ai.get("strengths"),
        "weaknesses": ai.get("weaknesses"),
        "matching_skills": ai.get("matching_skills"),
        "missing_skills": ai.get("missing_skills"),
        "interview_questions": ai.get("interview_questions"),
        "summary": ai.get("summary"),
    }