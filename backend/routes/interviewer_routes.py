from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from config.database import SessionLocal
from schemas.interview_schema import InterviewerCreate, InterviewerResponse
from services.interviewer_service import (
    create_interviewer,
    get_all_interviewers,
    update_interviewer,
    delete_interviewer,
    find_available_interviewers,
)

router = APIRouter(
    prefix="/interviewers",
    tags=["Interviewers"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=list[InterviewerResponse])
def list_interviewers(db: Session = Depends(get_db)):
    return get_all_interviewers(db)


@router.post("/", response_model=InterviewerResponse)
def add_interviewer(data: InterviewerCreate, db: Session = Depends(get_db)):
    return create_interviewer(db, data)


@router.put("/{interviewer_id}", response_model=InterviewerResponse)
def edit_interviewer(
    interviewer_id: int,
    data: InterviewerCreate,
    db: Session = Depends(get_db)
):
    return update_interviewer(db, interviewer_id, data)


@router.delete("/{interviewer_id}")
def remove_interviewer(interviewer_id: int, db: Session = Depends(get_db)):
    return delete_interviewer(db, interviewer_id)


@router.get("/suggest", response_model=list[InterviewerResponse])
def suggest_available(
    interview_round: str,
    date: str,
    time: str,
    end_time: str | None = None,
    db: Session = Depends(get_db)
):
    """
    "Check Availability" button target. AI-suggests active interviewers
    for this round who are free for the whole From (time) - To
    (end_time) window and haven't hit the daily cap (currently 2
    interviews/day) -- checked against our own interview records, not
    any external calendar. Sorted lightest-load first, so the top
    result is the recommended pick.

    end_time is optional for backwards compatibility -- if omitted, a
    1-hour block starting at `time` is assumed.
    """

    return find_available_interviewers(db, interview_round, date, time, end_time)
