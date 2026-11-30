from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from config.database import SessionLocal
from services.dashboard_service import (
    get_dashboard_stats,
    get_pipeline,
    get_top_candidates,
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    return get_dashboard_stats(db)


@router.get("/pipeline")
def pipeline(db: Session = Depends(get_db)):
    return get_pipeline(db)


@router.get("/top-candidates")
def top_candidates(db: Session = Depends(get_db)):
    return get_top_candidates(db)