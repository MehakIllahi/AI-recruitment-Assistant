from typing import List

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from config.database import SessionLocal
from schemas.offer_schema import OfferGenerateRequest, OfferLetterResponse
from services.offer_letter_service import (
    get_eligible_for_offer,
    generate_offer_letter,
    get_offer_letter,
    get_all_offers,
    send_offer_letter,
    get_offer_letter_pdf,
)

router = APIRouter(
    prefix="/offer",
    tags=["Offer Letter"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================
# Candidates Eligible For Offer (Passed Round 2)
# ============================================================

@router.get("/eligible")
def eligible(db: Session = Depends(get_db)):
    return get_eligible_for_offer(db)


# ============================================================
# All Offer Letters
# ============================================================

@router.get("/", response_model=List[OfferLetterResponse])
def all_offers(db: Session = Depends(get_db)):
    return get_all_offers(db)


# ============================================================
# Generate Offer Letter (AI)
# ============================================================

@router.post("/generate/{candidate_id}", response_model=OfferLetterResponse)
def generate(
    candidate_id: int,
    data: OfferGenerateRequest,
    db: Session = Depends(get_db)
):
    return generate_offer_letter(db, candidate_id, data)


# ============================================================
# Get Offer Letter For A Candidate
# ============================================================

@router.get("/{candidate_id}", response_model=OfferLetterResponse)
def get_offer(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    return get_offer_letter(db, candidate_id)


# ============================================================
# Send Offer Letter Email
# ============================================================

@router.post("/send/{candidate_id}", response_model=OfferLetterResponse)
def send_offer(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    return send_offer_letter(db, candidate_id)


# ============================================================
# Download Offer Letter As PDF
# ============================================================

@router.get("/{candidate_id}/pdf")
def download_offer_pdf(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    pdf_bytes, filename = get_offer_letter_pdf(db, candidate_id)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{filename}"'},
    )
