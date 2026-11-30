from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from models.interviewer import Interviewer
from models.interview import Interview


def create_interviewer(db: Session, data):

    existing = (
        db.query(Interviewer)
        .filter(Interviewer.email == data.email)
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="An interviewer with this email already exists."
        )

    interviewer = Interviewer(
        name=data.name,
        email=data.email,
        role=data.role,
        rounds=data.rounds,
        active=data.active
    )

    db.add(interviewer)
    db.commit()
    db.refresh(interviewer)

    return interviewer


def get_all_interviewers(db: Session):
    return db.query(Interviewer).order_by(Interviewer.name).all()


def update_interviewer(db: Session, interviewer_id: int, data):

    interviewer = (
        db.query(Interviewer)
        .filter(Interviewer.id == interviewer_id)
        .first()
    )

    if not interviewer:
        raise HTTPException(status_code=404, detail="Interviewer not found.")

    interviewer.name = data.name
    interviewer.email = data.email
    interviewer.role = data.role
    interviewer.rounds = data.rounds
    interviewer.active = data.active

    db.commit()
    db.refresh(interviewer)

    return interviewer


def delete_interviewer(db: Session, interviewer_id: int):

    interviewer = (
        db.query(Interviewer)
        .filter(Interviewer.id == interviewer_id)
        .first()
    )

    if not interviewer:
        raise HTTPException(status_code=404, detail="Interviewer not found.")

    db.delete(interviewer)
    db.commit()

    return {"status": "deleted"}


# ============================================================
# Round-robin pick for auto-scheduling
# ============================================================
#
# Picks the active interviewer assigned to this round who currently has
# the fewest *active* (Scheduled/Passed, i.e. not Cancelled/Failed)
# interviews on their plate. This spreads load instead of always
# handing every Round 2 to the first person in the table.

def get_next_interviewer(db: Session, interview_round: str):

    candidates = (
        db.query(Interviewer)
        .filter(
            Interviewer.active == True,  # noqa: E712
            Interviewer.rounds.contains(interview_round)
        )
        .all()
    )

    if not candidates:
        return None

    load = dict(
        db.query(Interview.interviewer_id, func.count(Interview.id))
        .filter(
            Interview.interviewer_id.isnot(None),
            Interview.status.notin_(["Cancelled", "Failed"])
        )
        .group_by(Interview.interviewer_id)
        .all()
    )

    candidates.sort(key=lambda i: load.get(i.id, 0))

    return candidates[0]


# ============================================================
# Availability -- checked against OUR OWN interview table, not
# Google Calendar. Rules:
#   1. An interviewer can't have two interviews whose From-To time
#      ranges overlap on the same date (not just the exact same start
#      time -- a 10:00-11:00 booking now also blocks 10:30-11:30).
#   2. An interviewer can't have more than DAILY_CAP active interviews
#      on the same date, even at different times.
# "Active" means not Cancelled/Failed -- a cancelled slot frees up
# both the overlap check and the daily count.
#
# Rows that don't have an explicit interview_end_time (legacy rows, or
# auto-scheduling which doesn't set one) are treated as a 1-hour block
# starting at interview_time, so old data keeps behaving the way it
# always did.
# ============================================================

DAILY_CAP = 2

DEFAULT_SLOT_MINUTES = 60

# Candidate times auto-scheduling tries, in order, when looking for an
# open slot for an interviewer on a given day. Each is treated as a
# DEFAULT_SLOT_MINUTES-long block, and they're spaced >= 60 minutes
# apart so back-to-back defaults never overlap each other.
CANDIDATE_TIMES = ["10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"]


def _to_minutes(value):
    """Accepts a datetime.time, 'HH:MM' / 'HH:MM:SS' string, and returns
    minutes-since-midnight as an int."""
    if hasattr(value, "hour"):
        return value.hour * 60 + value.minute
    parts = str(value).split(":")
    return int(parts[0]) * 60 + int(parts[1])


def _to_hhmm(value):
    return value.strftime("%H:%M") if hasattr(value, "strftime") else str(value)[:5]


def _slot_bounds(start, end=None):
    """Returns (start_minutes, end_minutes) for a booking. If no end is
    given, assumes a DEFAULT_SLOT_MINUTES block."""
    start_min = _to_minutes(start)
    end_min = _to_minutes(end) if end else start_min + DEFAULT_SLOT_MINUTES
    return start_min, end_min


def _overlaps(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a


def _active_interviews_on_date(
    db: Session, interviewer_id: int, date, exclude_interview_id=None
):
    query = db.query(Interview).filter(
        Interview.interviewer_id == interviewer_id,
        Interview.interview_date == date,
        Interview.status.notin_(["Cancelled", "Failed"]),
    )

    if exclude_interview_id:
        query = query.filter(Interview.id != exclude_interview_id)

    return query.all()


def check_interviewer_slot(
    db: Session,
    interviewer_id: int,
    date,
    time,
    end_time=None,
    exclude_interview_id=None,
):
    """
    Raises HTTPException(400) if this interviewer can't take a new
    interview in this date/From-To window. Called right before
    booking, and before rescheduling (in which case exclude_interview_id
    should be the row being moved, so it doesn't conflict with itself).
    """

    if not interviewer_id:
        return

    if end_time is not None and _to_minutes(end_time) <= _to_minutes(time):
        raise HTTPException(
            status_code=400,
            detail="Interview end time (To) must be after the start time (From).",
        )

    same_day = _active_interviews_on_date(
        db, interviewer_id, date, exclude_interview_id
    )

    new_start, new_end = _slot_bounds(time, end_time)

    for existing in same_day:
        existing_start, existing_end = _slot_bounds(
            existing.interview_time, existing.interview_end_time
        )

        if _overlaps(new_start, new_end, existing_start, existing_end):
            interviewer = (
                db.query(Interviewer)
                .filter(Interviewer.id == interviewer_id)
                .first()
            )
            name = interviewer.name if interviewer else "This interviewer"
            raise HTTPException(
                status_code=400,
                detail=(
                    f"{name} already has an interview from "
                    f"{_to_hhmm(existing.interview_time)} to "
                    f"{_to_hhmm(existing.interview_end_time) if existing.interview_end_time else _to_hhmm(existing.interview_time)} "
                    f"on {date} that overlaps this slot. Pick a different time."
                ),
            )

    if len(same_day) >= DAILY_CAP:
        interviewer = (
            db.query(Interviewer)
            .filter(Interviewer.id == interviewer_id)
            .first()
        )
        name = interviewer.name if interviewer else "This interviewer"
        raise HTTPException(
            status_code=400,
            detail=(
                f"{name} already has {DAILY_CAP} interviews on {date}, "
                f"which is the daily limit. Pick another interviewer or "
                f"another day."
            ),
        )


def find_available_interviewers(
    db: Session, interview_round: str, date, time, end_time=None
):
    """
    AI-suggest list: active interviewers who cover this round and have
    no time-range conflict in this From-To window and aren't at the
    daily cap. Sorted by current load (lightest first) so the top of
    the list is the best pick.
    """

    candidates = (
        db.query(Interviewer)
        .filter(
            Interviewer.active == True,  # noqa: E712
            Interviewer.rounds.contains(interview_round),
        )
        .all()
    )

    new_start, new_end = _slot_bounds(time, end_time)

    load = dict(
        db.query(Interview.interviewer_id, func.count(Interview.id))
        .filter(
            Interview.interviewer_id.isnot(None),
            Interview.status.notin_(["Cancelled", "Failed"]),
        )
        .group_by(Interview.interviewer_id)
        .all()
    )

    available = []

    for interviewer in candidates:

        same_day = _active_interviews_on_date(db, interviewer.id, date)

        if len(same_day) >= DAILY_CAP:
            continue

        clash = any(
            _overlaps(
                new_start,
                new_end,
                *_slot_bounds(e.interview_time, e.interview_end_time),
            )
            for e in same_day
        )

        if clash:
            continue

        available.append(interviewer)

    available.sort(key=lambda i: load.get(i.id, 0))

    return available


def find_next_open_slot_db(
    db: Session,
    interviewer_id: int,
    search_days=14,
    after_date=None,
    min_gap_days=1,
):
    """
    DB-only replacement for the old calendar-based slot finder, used
    by auto-scheduling. Scans forward, skipping weekends, for the first
    date this interviewer is under the daily cap, then picks the first
    candidate time (each a DEFAULT_SLOT_MINUTES block) that doesn't
    overlap an existing booking.

    When `after_date` is given (e.g. the candidate's previous round's
    interview date), the scan starts `min_gap_days` after it -- so
    e.g. Round 2 is never placed before, on, or the very next day
    after Round 1 if a bigger gap is required. Never starts earlier
    than tomorrow (relative to now), even if after_date is in the past.
    """

    today = datetime.now().date()
    earliest = today + timedelta(days=1)

    if after_date is not None:
        if hasattr(after_date, "date"):
            after_date = after_date.date()
        start_date = max(after_date + timedelta(days=min_gap_days), earliest)
    else:
        start_date = earliest

    day = datetime(start_date.year, start_date.month, start_date.day)

    for _ in range(search_days):

        if day.weekday() < 5:

            date_obj = day.date()

            same_day = _active_interviews_on_date(db, interviewer_id, date_obj)

            if len(same_day) < DAILY_CAP:

                busy = [
                    _slot_bounds(e.interview_time, e.interview_end_time)
                    for e in same_day
                ]

                for candidate_time in CANDIDATE_TIMES:
                    cand_start, cand_end = _slot_bounds(candidate_time)
                    if not any(
                        _overlaps(cand_start, cand_end, b_start, b_end)
                        for b_start, b_end in busy
                    ):
                        return day.strftime("%Y-%m-%d"), candidate_time

        day += timedelta(days=1)

    return None
