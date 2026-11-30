import os
import json

from sqlalchemy.orm import Session
from fastapi import HTTPException, UploadFile

from models.application import Application
from models.candidate import Candidate
from models.job import Job
from models.user import User
from models.screening import Screening
from models.screening_history import ScreeningHistory
from ai.matcher import score_resume_against_job
from services.resume_parser import extract_text
from services.ai_extractor import extract_candidate
from services.notification_service import notify, notify_all_hr
from services.email_service import send_email
from services.application_analysis_service import generate_hr_analysis, generate_candidate_analysis, generate_preview_analysis
from services.interview_service import auto_schedule_round1


def _score_tier(overall: float):
    """Same 3-tier thresholds ai/matcher.py already uses for bulk JD
    screening, so a portal application and a bulk-screened candidate with
    the same score always land in the same bucket."""
    if overall >= 60:
        return "Shortlisted", True, "Recommended"
    elif overall >= 40:
        return "HR Review", False, "Borderline"
    else:
        return "Rejected", False, "Not Recommended"


def _upsert_candidate_profile(db: Session, user: User, resume_text: str, parsed: dict) -> Candidate:
    # `user` may have been loaded on a different session (the auth
    # dependency's own session) -- re-fetch it on this session before
    # mutating it, or the candidate_id update below won't persist.
    user = db.query(User).filter(User.id == user.id).first()

    skills = parsed.get("skills", "")
    if isinstance(skills, list):
        skills = ", ".join(skills)

    candidate = None
    if user.candidate_id:
        candidate = db.query(Candidate).filter(Candidate.id == user.candidate_id).first()

    if candidate is None:
        candidate = Candidate(name=user.name, email=user.email)
        db.add(candidate)

    candidate.name = parsed.get("name") or user.name
    candidate.email = parsed.get("email") or user.email
    candidate.phone = parsed.get("phone")
    candidate.skills = skills
    candidate.experience = parsed.get("experience")
    candidate.education = parsed.get("education")
    candidate.summary = parsed.get("summary")
    candidate.resume_text = resume_text

    db.commit()
    db.refresh(candidate)

    user.candidate_id = candidate.id
    db.commit()

    return candidate


async def upload_resume_for_user(db: Session, user: User, file: UploadFile) -> Candidate:
    os.makedirs("uploads", exist_ok=True)

    # Prefix with the user id so re-uploads don't collide with (or get
    # shadowed by) another candidate's file of the same name.
    safe_name = f"user{user.id}_{file.filename}"
    file_location = f"uploads/{safe_name}"

    with open(file_location, "wb") as f:
        f.write(await file.read())

    resume_text = extract_text(file_location)
    parsed = extract_candidate(resume_text)

    candidate = _upsert_candidate_profile(db, user, resume_text, parsed)
    candidate.resume_filename = safe_name
    db.commit()
    db.refresh(candidate)

    return candidate


def _score_candidate_against_job(db: Session, user: User, job_id: int):
    """Shared by preview_application() and apply_to_job(): loads the
    candidate + job and returns (candidate, job, jd_text, scores, matching, missing)."""
    user = db.query(User).filter(User.id == user.id).first()

    if not user.candidate_id:
        raise HTTPException(400, "Upload your resume before checking your score")

    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    candidate = db.query(Candidate).filter(Candidate.id == user.candidate_id).first()

    jd_text = f"Job Title: {job.title}\n\n{job.description}\n\nRequired Skills: {job.required_skills}\nExperience: {job.experience}"

    scores = score_resume_against_job(candidate, jd_text)

    required_skills = {s.strip().lower() for s in (job.required_skills or "").split(",") if s.strip()}
    candidate_skills = {s.strip().lower() for s in (candidate.skills or "").split(",") if s.strip()}
    matching = required_skills & candidate_skills
    missing = required_skills - candidate_skills

    return user, candidate, job, jd_text, scores, matching, missing


def preview_application(db: Session, user: User, job_id: int) -> dict:
    """Score the candidate's resume against a job WITHOUT creating an
    Application or Screening row. Lets a candidate see their AI match
    score first and decide whether they actually want to apply."""

    _, candidate, job, _, scores, matching, missing = _score_candidate_against_job(db, user, job_id)

    ai_status, shortlisted, recommendation = _score_tier(scores["overall_score"])

    already_applied = (
        db.query(Application)
        .filter(Application.user_id == user.id, Application.job_id == job_id)
        .first()
        is not None
    )

    return {
        "job_id": job.id,
        **scores,
        "recommendation": recommendation,
        "ai_status": ai_status,
        "shortlisted": shortlisted,
        "matching_skills": ", ".join(sorted(matching)),
        "missing_skills": ", ".join(sorted(missing)),
        "already_applied": already_applied,
    }


def get_preview_analysis(db: Session, user: User, job_id: int) -> dict:
    """"Why this score?" for a candidate who has checked their AI score but
    not applied yet. Re-scores against the same job (deterministic given the
    same resume + job description) and runs it through the same candidate-
    facing AI analysis used post-application."""
    _, candidate, job, _, scores, matching, missing = _score_candidate_against_job(db, user, job_id)

    scores_with_skills = {
        **scores,
        "matching_skills": ", ".join(sorted(matching)),
        "missing_skills": ", ".join(sorted(missing)),
    }

    return generate_preview_analysis(candidate, job, scores_with_skills)


def apply_to_job(db: Session, user: User, job_id: int) -> Application:
    existing = (
        db.query(Application)
        .filter(Application.user_id == user.id, Application.job_id == job_id)
        .first()
    )
    if existing:
        raise HTTPException(400, "You already applied to this job")

    user, candidate, job, jd_text, scores, matching, missing = _score_candidate_against_job(db, user, job_id)

    overall = scores["overall_score"]
    ai_status, shortlisted, recommendation = _score_tier(overall)

    matching_str = ", ".join(sorted(matching))
    missing_str = ", ".join(sorted(missing))

    # Create the shared Screening record so this application plugs straight
    # into the existing Interview / Offer Letter / Timeline pipeline (they
    # all key off screening_id / candidate_id + job_title), the same as a
    # candidate who was bulk-screened against a pasted JD.
    screening = Screening(
        candidate_id=candidate.id,
        job_description=jd_text,
        job_title=job.title,
        faiss_score=scores["faiss_score"],
        skills_score=scores["skills_score"],
        experience_score=scores["experience_score"],
        education_score=scores["education_score"],
        resume_score=scores["resume_score"],
        ai_score=scores["ai_score"],
        overall_score=overall,
        ai_status=ai_status,
        shortlisted=shortlisted,
        matching_skills=matching_str,
        missing_skills=missing_str,
        recommendation=recommendation,
        decision="Pending",
        email_sent=False,
    )
    db.add(screening)
    db.flush()

    db.add(ScreeningHistory(
        screening_id=screening.id,
        candidate_id=candidate.id,
        status=ai_status,
        decision="Pending",
        remarks=f"Candidate applied via portal for {job.title}",
    ))

    application = Application(
        user_id=user.id,
        candidate_id=candidate.id,
        job_id=job.id,
        screening_id=screening.id,
        resume_path=None,
        faiss_score=scores["faiss_score"],
        skills_score=scores["skills_score"],
        experience_score=scores["experience_score"],
        education_score=scores["education_score"],
        resume_score=scores["resume_score"],
        ai_score=scores["ai_score"],
        overall_score=overall,
        recommendation=recommendation,
        matching_skills=matching_str,
        missing_skills=missing_str,
        status="applied",
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    # Keep the legacy Candidate row in sync so the existing Candidates/
    # Reports pages also reflect portal applicants, not just bulk-uploaded ones.
    candidate.faiss_score = scores["faiss_score"]
    candidate.skills_score = scores["skills_score"]
    candidate.experience_score = scores["experience_score"]
    candidate.education_score = scores["education_score"]
    candidate.resume_score = scores["resume_score"]
    candidate.ai_score = scores["ai_score"]
    candidate.overall_score = overall
    candidate.score = overall
    candidate.ai_status = ai_status
    candidate.shortlisted = shortlisted
    candidate.matching_skills = matching_str
    candidate.missing_skills = missing_str
    db.commit()

    notify_all_hr(
        db,
        title="New Application",
        message=f"{candidate.name or user.email} applied for {job.title} (score: {overall})",
        type="new_application",
        link=f"/hr/jobs/{job.id}/applications",
    )

    return application


def get_or_generate_analysis(db: Session, application_id: int, audience: str, requester: User) -> dict:
    """audience: 'hr' or 'candidate'. Cached (as JSON) on the Application row
    after first generation. Returns a structured dict: score_reason,
    matched_skills, missing_skills, strengths, risks, recommendation, advice,
    summary."""
    if audience not in ("hr", "candidate"):
        raise HTTPException(400, "audience must be 'hr' or 'candidate'")

    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(404, "Application not found")

    if audience == "candidate" and requester.role == "candidate" and application.user_id != requester.id:
        raise HTTPException(403, "Not your application")

    cached_field = "hr_analysis" if audience == "hr" else "candidate_analysis"
    cached = getattr(application, cached_field)
    if cached:
        try:
            return json.loads(cached)
        except (TypeError, ValueError):
            pass  # older cached rows may hold plain text - fall through and regenerate

    candidate = db.query(Candidate).filter(Candidate.id == application.candidate_id).first()
    job = db.query(Job).filter(Job.id == application.job_id).first()

    if audience == "hr":
        result = generate_hr_analysis(candidate, job, application)
    else:
        result = generate_candidate_analysis(candidate, job, application)

    setattr(application, cached_field, json.dumps(result))
    db.commit()

    return result


def get_my_applications(db: Session, user: User):
    return (
        db.query(Application)
        .filter(Application.user_id == user.id)
        .order_by(Application.applied_at.desc())
        .all()
    )


def get_job_applications(db: Session, job_id: int):
    return (
        db.query(Application)
        .filter(Application.job_id == job_id)
        .order_by(Application.applied_at.desc())
        .all()
    )


def decide_application(db: Session, application_id: int, decision: str) -> Application:
    """decision: 'approved' or 'rejected'"""
    if decision not in ("approved", "rejected"):
        raise HTTPException(400, "decision must be 'approved' or 'rejected'")

    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(404, "Application not found")

    from datetime import datetime
    application.status = decision
    application.decided_at = datetime.utcnow()
    db.commit()
    db.refresh(application)

    candidate = db.query(Candidate).filter(Candidate.id == application.candidate_id).first()
    job = db.query(Job).filter(Job.id == application.job_id).first()

    if candidate:
        candidate.decision = decision
        candidate.hr_status = decision
        if decision == "approved":
            candidate.ai_status = "Shortlisted"
            candidate.shortlisted = True
        else:
            candidate.ai_status = "Rejected"
            candidate.shortlisted = False
        db.commit()

    if application.screening_id:
        screening = db.query(Screening).filter(Screening.id == application.screening_id).first()
        if screening:
            screening.decision = "Approved" if decision == "approved" else "Rejected"
            if decision == "approved":
                # HR approval moves the candidate into the shortlist, which is
                # what makes them eligible for interview scheduling (see
                # get_eligible_for_round1, which only looks at ai_status ==
                # "Shortlisted"). Without this, an HR approval left the
                # candidate stuck in "HR Review" forever.
                screening.ai_status = "Shortlisted"
                screening.shortlisted = True
            else:
                # A hard HR rejection should drop the candidate out of interview
                # eligibility for this job, same as a low AI score would.
                screening.ai_status = "Rejected"
                screening.shortlisted = False
            db.add(ScreeningHistory(
                screening_id=screening.id,
                candidate_id=candidate.id if candidate else screening.candidate_id,
                status=screening.ai_status,
                decision=screening.decision,
                remarks=f"HR {decision} the application" + (f" for {job.title}" if job else ""),
            ))
            db.commit()

            if decision == "approved":
                try:
                    auto_schedule_round1(db, candidate, screening)
                except Exception as e:
                    print("[auto-schedule] Round 1 scheduling after approval failed:", e)

    title = "Application Approved" if decision == "approved" else "Application Update"
    message = (
        f"You've been approved for {job.title}!"
        if decision == "approved"
        else f"Your application for {job.title} was not selected this time."
    )

    notify(
        db,
        user_id=application.user_id,
        title=title,
        message=message,
        type="status_update",
        link=f"/candidate/applications/{application.id}",
    )

    if candidate and candidate.email:
        try:
            send_email(
                receiver=candidate.email,
                subject=title,
                body=message,
            )
        except Exception as e:
            print("Application decision email failed:", e)

    return application
