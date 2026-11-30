from datetime import datetime, time

from sqlalchemy.orm import Session

from models.candidate import Candidate
from models.screening import Screening
from models.screening_history import ScreeningHistory
from models.interview import Interview
from models.offer_letter import OfferLetter

def _combine_date_time(d, t):
    """Combine an Interview's separate Date + Time columns into one datetime
    so it can be sorted alongside ScreeningHistory.created_at."""

    if not d:
        return None

    if t:
        return datetime.combine(d, t)

    return datetime.combine(d, time.min)


def _interview_stage_label(interview: Interview):

    if interview.interview_round:
        return f"Interview - {interview.interview_round}"

    return "Interview"


def _interview_remarks(interview: Interview):

    parts = []

    if interview.interview_mode:
        parts.append(interview.interview_mode)

    if interview.interviewer:
        parts.append(f"with {interview.interviewer}")

    if interview.notes:
        parts.append(f"- {interview.notes}")

    return " ".join(parts) if parts else None


def get_candidate_job_timelines(db: Session, candidate_id: int):
    """
    Build a per-job (per-screening) chronological timeline for one candidate.

    Every row in `screenings` represents one job application (Python
    Developer, Full Stack Developer, etc). We stitch together everything
    that happened for that specific job: the AI screening decision, every
    HR/AI status change recorded in `screening_history`, and every
    interview round scheduled against that screening. The result is one
    ordered timeline PER JOB, not one flat list mixing jobs together.
    """

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        return None

    screenings = (
        db.query(Screening)
        .filter(Screening.candidate_id == candidate_id)
        .order_by(Screening.created_at.asc())
        .all()
    )

    jobs = []

    for screening in screenings:

        events = []

        # Resume
        events.append({
            "type": "resume",
            "stage": "Resume Uploaded",
            "status": "Completed",
            "remarks": "Resume uploaded successfully",
            "date": screening.created_at,
        })

        # AI Screening
        events.append({
            "type": "ai",
            "stage": "AI Screening",
            "status": screening.ai_status or "Pending",
            "remarks": screening.recommendation,
            "score": screening.overall_score,
            "date": screening.created_at,
        })

        history_rows = (
            db.query(ScreeningHistory)
            .filter(ScreeningHistory.screening_id == screening.id)
            .all()
        )

        for h in history_rows:
            events.append({
                "type": "screening",
                "stage": h.status,
                "status": h.decision,
                "remarks": h.remarks,
                "date": h.created_at,
            })

        interview_rows = (
            db.query(Interview)
            .filter(Interview.screening_id == screening.id)
            .all()
        )

        for iv in interview_rows:
            events.append({
                "type": "interview",
                "stage": _interview_stage_label(iv),
                "status": iv.status,
                "meeting_link": iv.meeting_link,
                "interviewer": iv.interviewer,
                "mode": iv.interview_mode,
                "location": iv.location,
                "remarks": _interview_remarks(iv),
                # Shown to the user: the actual (scheduled) interview slot.
                "date": _combine_date_time(iv.interview_date, iv.interview_time)
                or iv.created_at,
                # Used only for ordering: when this record was last actioned
                # (scheduled/passed/failed/etc). The scheduled slot itself
                # can be in the future relative to other events (e.g. an
                # interview booked for next week is still "further along"
                # in the process today than an offer generated afterwards),
                # so we must not sort on the scheduled date/time.
                "_sort_date": iv.updated_at or iv.created_at,
            })

        offer_rows = (
            db.query(OfferLetter)
            .filter(OfferLetter.screening_id == screening.id)
            .all()
        )

        for offer in offer_rows:
            events.append({
                "type": "offer",
                "stage": "Offer Letter",
                "status": offer.status,
                "remarks": f"{offer.job_title or screening.job_title} · {offer.salary}" if offer.salary else offer.job_title,
                "date": offer.updated_at or offer.created_at,
            })

        events.sort(key=lambda e: e.get("_sort_date") or e["date"] or datetime.min)

        for e in events:
            e.pop("_sort_date", None)

        jobs.append({

                "screening_id": screening.id,

                "job_title": screening.job_title or "Unknown Position",

                "applied_on": screening.created_at,

                "overall_score": screening.overall_score,

                "final_status": screening.ai_status or screening.decision or "Pending",

                "current_stage": events[-1]["stage"] if events else "Applied",

                "total_interviews": len(interview_rows),

                "total_offers": len(offer_rows),

                "timeline": events,
            })

    return {
        "candidate": {
            "id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
        },
        "jobs": jobs,
    }
