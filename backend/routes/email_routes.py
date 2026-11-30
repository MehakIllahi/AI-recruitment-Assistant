from fastapi import APIRouter, Depends, HTTPException
from models.screening_history import ScreeningHistory
from sqlalchemy.orm import Session

from config.database import SessionLocal
from models.candidate import Candidate
from models.screening import Screening
from services.email_service import (
    send_interview_email,
    send_rejection_email
)

router = APIRouter(
    prefix="/email",
    tags=["Email"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ===================================================
# Send Interview Email (Shortlisted Candidates)
# ===================================================

@router.post("/send/{candidate_id}")
def send_shortlist_email(
    candidate_id: int,
    db: Session = Depends(get_db)
):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    screening = (
        db.query(Screening)
        .filter(Screening.candidate_id == candidate.id)
        .order_by(Screening.id.desc())
        .first()
    )

    if not screening:
        raise HTTPException(
            status_code=404,
            detail="Screening not found"
        )

    if screening.email_sent:
        return {
            "message": "Email already sent."
        }

    if screening.ai_status != "Shortlisted":
        return {
            "message": "Candidate is not shortlisted."
        }

    success = send_interview_email(candidate)

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to send email."
        )

    # Candidate table
    candidate.email_sent = True
    candidate.email_type = "Interview"

    # Screening table
    screening.email_sent = True
    screening.email_type = "Interview"

    db.commit()
    history = ScreeningHistory(
    screening_id=screening.id,
    candidate_id=candidate.id,
    status="Shortlisted",
    decision="Interview Email Sent",
    remarks="Interview email sent"
)

    db.add(history)
    db.commit()

    return {
        "message": "Interview email sent successfully."
    }

# ===================================================
# Send Rejection Email
# ===================================================

@router.post("/reject/{candidate_id}")
def send_reject_email(
    candidate_id: int,
    db: Session = Depends(get_db)
):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    screening = (
        db.query(Screening)
        .filter(Screening.candidate_id == candidate.id)
        .order_by(Screening.id.desc())
        .first()
    )

    if not screening:
        raise HTTPException(
            status_code=404,
            detail="Screening not found"
        )

    if screening.email_sent:
        return {
            "message": "Email already sent."
        }

    if screening.ai_status != "Rejected":
        return {
            "message": "Candidate is not rejected."
        }

    success = send_rejection_email(candidate)

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to send email."
        )

    # Candidate table
    candidate.email_sent = True
    candidate.email_type = "Rejection"

    # Screening table
    screening.email_sent = True
    screening.email_type = "Rejection"

    db.commit()
    history = ScreeningHistory(
        screening_id=screening.id,
        candidate_id=candidate.id,
        status="Rejected",
        decision="Rejection Email Sent",
        remarks="Rejection email sent"
    )

    db.add(history)
    db.commit()
    return {
        "message": "Rejection email sent successfully.",
        "screening": screening,
        "ai_status": screening.ai_status,
        "shortlisted": screening.shortlisted,   
    }

# ===================================================
# HR APPROVES Candidate
# ===================================================

@router.post("/hr/approve/{candidate_id}")
def hr_approve_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    screening = (
        db.query(Screening)
        .filter(Screening.candidate_id == candidate.id)
        .order_by(Screening.id.desc())
        .first()
    )

    if not screening:
        raise HTTPException(
            status_code=404,
            detail="Screening not found"
        )

    # Update Candidate
    candidate.hr_status = "Approved"
    candidate.ai_status = "Shortlisted"
    candidate.decision = "Approved"
    candidate.shortlisted = True

    # Update Screening
    screening.ai_status = "Shortlisted"
    screening.decision = "Approved"
    screening.shortlisted = True

    # Save History
    history = ScreeningHistory(
        screening_id=screening.id,
        candidate_id=candidate.id,
        status="Shortlisted",
        decision="Approved",
        remarks="Approved by HR"
    )

    db.add(history)

    db.commit()

    return {
        "message": "Candidate approved successfully.",
        "candidate_id": candidate.id,
        "ai_status": candidate.ai_status,
        "decision": candidate.decision
    }
# ===================================================
# HR Rejects Candidate
# ===================================================

@router.post("/hr/reject/{candidate_id}")
def hr_reject_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    screening = (
        db.query(Screening)
        .filter(Screening.candidate_id == candidate.id)
        .order_by(Screening.id.desc())
        .first()
    )

    if not screening:
        raise HTTPException(
            status_code=404,
            detail="Screening not found"
        )

    # Update Candidate
    candidate.hr_status = "Rejected"
    candidate.ai_status = "Rejected"
    candidate.shortlisted = False
    candidate.decision = "Rejected"

    # Update Screening
    screening.ai_status = "Rejected"
    screening.decision = "Rejected"
    screening.shortlisted = False

    # Save History
    history = ScreeningHistory(
        screening_id=screening.id,
        candidate_id=candidate.id,
        status="Rejected",
        decision="Rejected",
        remarks="Rejected by HR"
    )

    db.add(history)

    db.commit()

    return {
        "message": "Candidate rejected successfully.",
        "candidate_id": candidate.id,
        "ai_status": candidate.ai_status,
        "decision": candidate.decision
    }
