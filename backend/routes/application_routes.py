from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os

from config.database import SessionLocal
from models.user import User
from models.candidate import Candidate
from services.auth_service import get_current_user, require_role
from services.application_service import (
    upload_resume_for_user,
    preview_application,
    apply_to_job,
    get_my_applications,
    get_job_applications,
    decide_application,
    get_or_generate_analysis,
    get_preview_analysis,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _serialize(a, db: Session = None):
    candidate_name = None
    candidate_email = None
    if db is not None and a.candidate_id:
        c = db.query(Candidate).filter(Candidate.id == a.candidate_id).first()
        if c:
            candidate_name = c.name
            candidate_email = c.email

    return {
        "id": a.id,
        "job_id": a.job_id,
        "candidate_id": a.candidate_id,
        "candidate_name": candidate_name,
        "candidate_email": candidate_email,
        "user_id": a.user_id,
        "screening_id": a.screening_id,
        "faiss_score": a.faiss_score,
        "skills_score": a.skills_score,
        "experience_score": a.experience_score,
        "education_score": a.education_score,
        "resume_score": a.resume_score,
        "ai_score": a.ai_score,
        "overall_score": a.overall_score,
        "recommendation": a.recommendation,
        "matching_skills": a.matching_skills,
        "missing_skills": a.missing_skills,
        "hr_analysis": a.hr_analysis,
        "candidate_analysis": a.candidate_analysis,
        "status": a.status,
        "applied_at": a.applied_at,
        "decided_at": a.decided_at,
    }


# ---------------- Candidate side ----------------

@router.post("/resume")
async def upload_resume(
    file: UploadFile = File(...),
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    candidate = await upload_resume_for_user(db, user, file)
    return {"message": "Resume uploaded", "candidate_id": candidate.id}


@router.get("/resume/me")
def my_resume_info(
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    """Tells the candidate dashboard whether a resume is on file, so it can
    show a small preview icon without exposing the file path directly."""
    candidate = db.query(Candidate).filter(Candidate.id == user.candidate_id).first() if user.candidate_id else None

    if not candidate or not candidate.resume_filename:
        return {"has_resume": False}

    return {
        "has_resume": True,
        "filename": candidate.resume_filename,
    }


@router.get("/resume/me/file")
def my_resume_file(
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    candidate = db.query(Candidate).filter(Candidate.id == user.candidate_id).first() if user.candidate_id else None

    if not candidate or not candidate.resume_filename:
        raise HTTPException(404, "No resume on file")

    path = f"uploads/{candidate.resume_filename}"
    if not os.path.exists(path):
        raise HTTPException(404, "Resume file missing on server")

    return FileResponse(path, filename=candidate.resume_filename)


@router.post("/preview/{job_id}")
def preview(
    job_id: int,
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    """Score the candidate's resume against a job without applying, so they
    can see their AI match score first and decide whether to apply."""
    return preview_application(db, user, job_id)


@router.get("/preview/{job_id}/why")
def preview_why(
    job_id: int,
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    """"Why this score?" explanation for a checked-but-not-applied preview."""
    return get_preview_analysis(db, user, job_id)


@router.post("/apply/{job_id}")
def apply(
    job_id: int,
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    application = apply_to_job(db, user, job_id)
    return _serialize(application, db)


@router.get("/my")
def my_applications(
    user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    return [_serialize(a, db) for a in get_my_applications(db, user)]


# ---------------- HR side ----------------

@router.get("/job/{job_id}")
def job_applications(
    job_id: int,
    user: User = Depends(require_role("hr")),
    db: Session = Depends(get_db),
):
    return [_serialize(a, db) for a in get_job_applications(db, job_id)]


@router.put("/{application_id}/decision")
def decide(
    application_id: int,
    decision: str,
    user: User = Depends(require_role("hr")),
    db: Session = Depends(get_db),
):
    application = decide_application(db, application_id, decision)
    return _serialize(application, db)


# ---------------- Shared: AI analysis (audience-specific) ----------------

@router.get("/{application_id}/analysis")
def analysis(
    application_id: int,
    audience: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    text = get_or_generate_analysis(db, application_id, audience, user)
    return {"analysis": text}
