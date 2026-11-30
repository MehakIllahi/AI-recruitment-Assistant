from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date, time
from typing import Optional

from config.database import SessionLocal
from schemas.interview_schema import InterviewResponse
from services.interview_service import (
    create_interview,
    get_all_interviews,
    get_eligible_for_round1,
    get_eligible_for_round2,
    complete_interview,
    pass_interview,
    fail_interview,
    cancel_interview,
    reschedule_interview,
)

router = APIRouter(
    prefix="/interview",
    tags=["Interview"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class InterviewCreate(BaseModel):

    candidate_id: int

    screening_id: int

    job_title: str

    interview_round: str

    interviewer: str

    interviewer_id: Optional[int] = None

    interview_date: date

    interview_time: time            # "From"

    interview_end_time: Optional[time] = None   # "To"

    interview_mode: str

    meeting_link: str = ""

    location: str = ""

    notes: str = ""


class FeedbackBody(BaseModel):
    feedback: str = ""


class RescheduleBody(BaseModel):
    interview_date: date
    interview_time: time            # "From"
    interview_end_time: Optional[time] = None   # "To"
    interviewer: str
    interviewer_id: Optional[int] = None


@router.get("/")
def interviews(db: Session = Depends(get_db)):
    return get_all_interviews(db)


@router.post("/schedule", response_model=InterviewResponse)
def schedule_interview(
    interview: InterviewCreate,
    db: Session = Depends(get_db)
):
    return create_interview(db, interview)


# ============================================================
# Eligible Candidates For Round 1 (Shortlisted, no interview yet)
# ============================================================

@router.get("/eligible")
def eligible_for_round1(db: Session = Depends(get_db)):
    return get_eligible_for_round1(db)


# ============================================================
# Eligible Candidates For Round 2 (Passed Round 1)
# ============================================================

@router.get("/round2-eligible")
def eligible_for_round2(db: Session = Depends(get_db)):
    return get_eligible_for_round2(db)


# ============================================================
# Complete / Pass / Fail / Cancel / Reschedule
# ============================================================

@router.put("/{interview_id}/complete", response_model=InterviewResponse)
def complete(
    interview_id: int,
    body: FeedbackBody,
    db: Session = Depends(get_db)
):
    try:
        return complete_interview(db, interview_id, body.feedback)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{interview_id}/pass", response_model=InterviewResponse)
def pass_round(
    interview_id: int,
    body: FeedbackBody,
    db: Session = Depends(get_db)
):
    try:
        return pass_interview(db, interview_id, body.feedback)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{interview_id}/fail", response_model=InterviewResponse)
def fail_round(
    interview_id: int,
    body: FeedbackBody,
    db: Session = Depends(get_db)
):
    try:
        return fail_interview(db, interview_id, body.feedback)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{interview_id}/cancel", response_model=InterviewResponse)
def cancel(
    interview_id: int,
    db: Session = Depends(get_db)
):
    try:
        return cancel_interview(db, interview_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{interview_id}/reschedule", response_model=InterviewResponse)
def reschedule(
    interview_id: int,
    body: RescheduleBody,
    db: Session = Depends(get_db)
):
    try:
        return reschedule_interview(
            db,
            interview_id,
            body.interview_date,
            body.interview_time,
            body.interviewer,
            body.interviewer_id,
            body.interview_end_time,
        )
    except HTTPException:
        # Raised by the availability check (e.g. double-booking) --
        # re-raise as-is so the real detail message reaches the UI.
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
