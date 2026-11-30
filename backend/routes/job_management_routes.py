from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config.database import SessionLocal
from models.job import Job
from models.user import User
from schemas.job_management_schema import JobCreate, JobUpdate, GenerateJDRequest
from services.auth_service import require_role, get_current_user
from services.jd_service import generate_job_description

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _serialize(job: Job):
    return {
        "id": job.id,
        "title": job.title,
        "description": job.description,
        "required_skills": job.required_skills,
        "experience": job.experience,
        "location": job.location,
        "department": job.department,
        "status": job.status,
        "created_at": job.created_at,
    }


# Anyone logged in (candidate or hr) can browse open jobs
@router.get("/")
def list_jobs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Job)
    if user.role == "candidate":
        query = query.filter(Job.status == "open")
    jobs = query.order_by(Job.created_at.desc()).all()
    return [_serialize(j) for j in jobs]


@router.get("/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    return _serialize(job)


@router.post("/")
def create_job(data: JobCreate, db: Session = Depends(get_db), user: User = Depends(require_role("hr"))):
    job = Job(**data.model_dump(), posted_by=user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    return _serialize(job)


@router.put("/{job_id}")
def update_job(job_id: int, data: JobUpdate, db: Session = Depends(get_db), user: User = Depends(require_role("hr"))):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return _serialize(job)


@router.delete("/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db), user: User = Depends(require_role("hr"))):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    db.delete(job)
    db.commit()
    return {"message": "Job deleted"}


@router.post("/generate-description")
def generate_description(data: GenerateJDRequest, user: User = Depends(require_role("hr"))):
    text = generate_job_description(
        title=data.title,
        department=data.department,
        experience=data.experience,
        key_skills=data.key_skills,
    )
    return {"description": text}
