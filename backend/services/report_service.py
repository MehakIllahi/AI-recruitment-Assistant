from sqlalchemy.orm import Session

from models.candidate import Candidate
from models.screening import Screening
from models.screening_history import ScreeningHistory


def get_all_reports(db: Session):

    candidates = db.query(Candidate).all()

    result = []

    for candidate in candidates:

        latest = (
            db.query(ScreeningHistory)
            .filter(
                ScreeningHistory.candidate_id == candidate.id
            )
            .order_by(
                ScreeningHistory.created_at.desc()
            )
            .first()
        )

        result.append({

            "id": candidate.id,

            "name": candidate.name,

            "email": candidate.email,

            "score": candidate.score,
            "status": latest.status if latest else "Pending",

            "decision": latest.decision if latest else "-",

            "updated_at": latest.created_at if latest else None

        })

    return result


def get_candidate_report(
    db: Session,
    candidate_id: int
):

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )

    history = (
        db.query(ScreeningHistory, Screening)
        .join(
            Screening,
            Screening.id == ScreeningHistory.screening_id
        )
        .filter(
            ScreeningHistory.candidate_id == candidate_id
        )
        .order_by(
            ScreeningHistory.created_at.asc()
        )
        .all()
    )

    timeline = []

    for sh, s in history:

        timeline.append({

            "status": sh.status,

            "decision": sh.decision,

            "remarks": sh.remarks,

            "date": sh.created_at,

            "jobtitle": s.job_title if s else None,

            "jb": s.job_description if s else None,

        })

    return {

        "candidate": candidate,

        "history": timeline

    }