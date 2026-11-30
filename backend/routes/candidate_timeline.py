from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config.database import SessionLocal
from services.timeline_service import get_candidate_job_timelines

router = APIRouter(
    prefix="/timeline",
    tags=["Candidate Timeline"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/{candidate_id}")
def get_candidate_timeline(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    timeline = get_candidate_job_timelines(db, candidate_id)

    if not timeline:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return timeline