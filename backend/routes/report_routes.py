from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config.database import SessionLocal

from services.report_service import (
    get_all_reports,
    get_candidate_report,
)
from services.timeline_service import get_candidate_job_timelines

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==========================================
# All Candidates Report
# ==========================================

@router.get("/")
def reports(
    db: Session = Depends(get_db)
):
    return get_all_reports(db)


# ==========================================
# Single Candidate Timeline
# ==========================================

@router.get("/{candidate_id}")
def candidate_report(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    return get_candidate_report(db, candidate_id)


# ==========================================
# Candidate Timeline Grouped Per Job
# (Python Developer -> ... , Full Stack -> ...)
# ==========================================

@router.get("/job-timeline/{candidate_id}")
def candidate_job_timeline(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    result = get_candidate_job_timelines(db, candidate_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return result