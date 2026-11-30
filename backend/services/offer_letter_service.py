from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.offer_letter import OfferLetter
from models.candidate import Candidate
from models.screening import Screening
from models.interview import Interview
from models.screening_history import ScreeningHistory

from services.email_service import send_offer_letter_email
from services.ai_client import call_ai


# ============================================================
# Fallback Template (used if AI generation fails / no key)
# ============================================================

def _fallback_offer_text(candidate_name, job_title, salary, joining_date, hr_name):

    return f"""Dear {candidate_name},

Congratulations!

We are delighted to offer you the position of {job_title} with our organization.

Compensation: {salary}
Proposed Joining Date: {joining_date}

This offer is extended based on your outstanding performance throughout our
interview process. We were impressed by your skills and believe you will be
a valuable addition to our team.

Please confirm your acceptance of this offer at your earliest convenience so
we may proceed with onboarding formalities.

We look forward to welcoming you aboard.

Best Regards,
{hr_name}
Recruitment Department"""


# ============================================================
# AI Offer Letter Generation
# ============================================================

def _generate_offer_content(candidate_name, job_title, salary, joining_date, hr_name):

    prompt = f"""
Write a formal, warm job offer letter email body.

Candidate Name: {candidate_name}
Job Title: {job_title}
Salary / Compensation: {salary}
Joining Date: {joining_date}
HR Sender Name: {hr_name}

Include:
- Congratulations opening
- The job title being offered
- Compensation and joining date
- A short note that the offer follows successful completion of both interview rounds
- A request to confirm acceptance
- A professional sign-off from {hr_name}, Recruitment Department

Return only the email body text, no subject line, no markdown.
"""

    try:
        text = call_ai(prompt, temperature=0.3).strip()
        return text or _fallback_offer_text(
            candidate_name, job_title, salary, joining_date, hr_name
        )
    except Exception as e:
        print("OFFER LETTER AI ERROR:", e)
        return _fallback_offer_text(
            candidate_name, job_title, salary, joining_date, hr_name
        )


# ============================================================
# Candidates Eligible For Offer (Passed Round 2)
# ============================================================

def get_eligible_for_offer(db: Session):

    rows = (
        db.query(Interview, Candidate, Screening)
        .join(Candidate, Interview.candidate_id == Candidate.id)
        .join(Screening, Interview.screening_id == Screening.id)
        .filter(
            Interview.interview_round == "Round 2",
            Interview.status == "Passed"
        )
        .all()
    )

    result = []

    for interview, candidate, screening in rows:

        existing_offer = (
            db.query(OfferLetter)
            .filter(OfferLetter.candidate_id == candidate.id)
            .first()
        )

        result.append({
            "candidate_id": candidate.id,
            "screening_id": screening.id,
            "name": candidate.name,
            "email": candidate.email,
            "job_title": interview.job_title,
            "offer_status": existing_offer.status if existing_offer else None,
            "offer_id": existing_offer.id if existing_offer else None
        })

    return result


# ============================================================
# Generate Offer Letter
# ============================================================

def generate_offer_letter(db: Session, candidate_id: int, data):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    round2 = (
        db.query(Interview)
        .filter(
            Interview.candidate_id == candidate_id,
            Interview.interview_round == "Round 2",
            Interview.status == "Passed"
        )
        .order_by(Interview.id.desc())
        .first()
    )

    if not round2:
        raise HTTPException(
            status_code=400,
            detail="Candidate has not passed Round 2 yet."
        )

    content = _generate_offer_content(
        candidate.name,
        round2.job_title,
        data.salary,
        str(data.joining_date),
        data.hr_name
    )

    offer = (
        db.query(OfferLetter)
        .filter(OfferLetter.candidate_id == candidate_id)
        .first()
    )

    if offer:
        offer.job_title = round2.job_title
        offer.salary = data.salary
        offer.joining_date = data.joining_date
        offer.hr_name = data.hr_name
        offer.content = content
        offer.status = "Generated"
    else:
        offer = OfferLetter(
            candidate_id=candidate_id,
            screening_id=round2.screening_id,
            job_title=round2.job_title,
            salary=data.salary,
            joining_date=data.joining_date,
            hr_name=data.hr_name,
            content=content,
            status="Generated"
        )
        db.add(offer)

    db.commit()
    db.refresh(offer)

    history = ScreeningHistory(
        screening_id=round2.screening_id,
        candidate_id=candidate_id,
        status="Offer Letter Generated",
        decision="Offer Generated",
        remarks="AI generated offer letter."
    )

    db.add(history)
    db.commit()

    return offer


# ============================================================
# Get Offer Letter
# ============================================================

def get_offer_letter(db: Session, candidate_id: int):

    offer = (
        db.query(OfferLetter)
        .filter(OfferLetter.candidate_id == candidate_id)
        .first()
    )

    if not offer:
        raise HTTPException(status_code=404, detail="Offer letter not found.")

    return offer


# ============================================================
# All Offer Letters
# ============================================================

def get_all_offers(db: Session):

    return db.query(OfferLetter).order_by(OfferLetter.id.desc()).all()


# ============================================================
# Offer Letter As PDF (download)
# ============================================================

def get_offer_letter_pdf(db: Session, candidate_id: int):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    offer = (
        db.query(OfferLetter)
        .filter(OfferLetter.candidate_id == candidate_id)
        .first()
    )

    if not offer:
        raise HTTPException(
            status_code=404,
            detail="Generate the offer letter before downloading it."
        )

    if not (offer.content or "").strip():
        raise HTTPException(
            status_code=400,
            detail="This offer letter has no content yet. Regenerate it before downloading."
        )

    from services.pdf_service import generate_offer_letter_pdf

    pdf_bytes = generate_offer_letter_pdf(offer, candidate)

    safe_name = "".join(
        c for c in (candidate.name or "candidate") if c.isalnum() or c in (" ", "_", "-")
    ).strip()

    filename = f"Offer_Letter_{safe_name or 'candidate'}.pdf"

    return pdf_bytes, filename


# ============================================================
# Send Offer Letter Email
# ============================================================

def send_offer_letter(db: Session, candidate_id: int):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    offer = (
        db.query(OfferLetter)
        .filter(OfferLetter.candidate_id == candidate_id)
        .first()
    )

    if not offer:
        raise HTTPException(
            status_code=404,
            detail="Generate the offer letter before sending it."
        )

    success = send_offer_letter_email(candidate, offer)

    if not success:
        raise HTTPException(status_code=500, detail="Failed to send offer email.")

    offer.status = "Sent"

    screening = (
        db.query(Screening)
        .filter(Screening.id == offer.screening_id)
        .first()
    )

    if screening:
        screening.ai_status = "Offer Sent"
        screening.decision = "Offer Sent"
        screening.email_sent = True
        screening.email_type = "Offer Letter"

    candidate.ai_status = "Offer Sent"
    candidate.decision = "Offer Sent"
    candidate.email_sent = True
    candidate.email_type = "Offer Letter"

    history = ScreeningHistory(
        screening_id=offer.screening_id,
        candidate_id=candidate_id,
        status="Offer Letter Sent",
        decision="Offer Sent",
        remarks="Offer letter emailed to candidate."
    )

    db.add(history)
    db.commit()
    db.refresh(offer)

    return offer
