from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
import json
from datetime import datetime, timedelta

from models.interview import Interview
from models.candidate import Candidate
from models.screening import Screening
from models.screening_history import ScreeningHistory
from models.interviewer import Interviewer
from models.user import User
from services.interviewer_service import (
    get_next_interviewer,
    check_interviewer_slot,
    find_next_open_slot_db,
    _active_interviews_on_date,
    _slot_bounds,
    _overlaps,
    CANDIDATE_TIMES,
    DAILY_CAP,
)
from services.calendar_service import (
    schedule_interview as create_calendar_event,
)
from services.notification_service import notify
from services.ai_client import call_ai_json
from services.scheduling_agent import run_scheduling_agent

from services.email_service import (
    send_round1_complete_email,
    send_interview_scheduled_email,
    send_round2_complete_email,
)


# ============================================================
# Notify the candidate's portal account that an interview was
# scheduled/rescheduled -- points them at their email for the details
# rather than duplicating the full details in the notification itself.
# ============================================================

def _notify_candidate_interview(db: Session, candidate, interview, rescheduled=False):

    if not candidate:
        return

    user = (
        db.query(User)
        .filter(User.candidate_id == candidate.id)
        .first()
    )

    if not user:
        user = (
            db.query(User)
            .filter(User.email == candidate.email, User.role == "candidate")
            .first()
        )

    if not user:
        return

    action = "rescheduled" if rescheduled else "scheduled"

    notify(
        db,
        user_id=user.id,
        title=f"Interview {interview.interview_round} {'Rescheduled' if rescheduled else 'Scheduled'}",
        message=(
            f"Your {interview.interview_round} interview for "
            f"{interview.job_title} has been {action}. Check your email "
            f"for the full details."
        ),
        type="interview_scheduled",
        link="/candidate/applications",
    )


# ============================================================
# Schedule Interview (Round 1 / Round 2)
# ============================================================

def create_interview(db: Session, data):

    # ---------------------------------------
    # Candidate
    # ---------------------------------------

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == data.candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    # ---------------------------------------
    # Screening
    # ---------------------------------------

    if data.screening_id:

        screening = (
            db.query(Screening)
            .filter(Screening.id == data.screening_id)
            .first()
        )

    else:

        screening = (
            db.query(Screening)
            .filter(
                Screening.candidate_id == data.candidate_id,
                Screening.job_title == data.job_title
            )
            .order_by(Screening.id.desc())
            .first()
        )

    if screening is None:

        raise HTTPException(
            status_code=404,
            detail="No screening record found for this candidate."
        )

    # Always use database screening id

    data.screening_id = screening.id

    # ---------------------------------------
    # Guard against duplicate rows: if this candidate already has an
    # active (non-cancelled/non-failed) interview for this exact round
    # ON THIS SAME APPLICATION (job), don't create a second one — point
    # at Reschedule instead. Scoped by screening_id so a candidate who
    # already has a Round 1/2 for one job can still be scheduled fresh
    # for a different job.
    # ---------------------------------------

    existing = (
        db.query(Interview)
        .filter(
            Interview.candidate_id == data.candidate_id,
            Interview.screening_id == data.screening_id,
            Interview.interview_round == data.interview_round,
            Interview.status.notin_(["Cancelled", "Failed"]),
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail=(
                f"{data.interview_round} is already scheduled for this "
                f"candidate (status: {existing.status}). Use Reschedule "
                f"on the existing row instead of scheduling a new one."
            ),
        )

    meeting_link = ""

    interviewer_record = None

    interviewer_id = getattr(data, "interviewer_id", None)

    interview_end_time = getattr(data, "interview_end_time", None)

    # From/To sanity check -- also enforced inside check_interviewer_slot,
    # but that's skipped entirely when no interviewer_id is set, so check
    # it here too whenever an end time was actually supplied.
    if interview_end_time is not None and interview_end_time <= data.interview_time:
        raise HTTPException(
            status_code=400,
            detail="Interview end time (To) must be after the start time (From).",
        )

    if interviewer_id:

        interviewer_record = (
            db.query(Interviewer)
            .filter(Interviewer.id == interviewer_id)
            .first()
        )

        # Overlap / daily-cap check for the full From-To window, against
        # our own interview table -- not Google Calendar.
        check_interviewer_slot(
            db,
            interviewer_id,
            data.interview_date,
            data.interview_time,
            end_time=interview_end_time,
        )

    # ---------------------------------------
    # Google Meet
    # ---------------------------------------

    if data.interview_mode == "Google Meet":

        try:

            result = create_calendar_event(

                candidate_email=candidate.email,

                title=f"{data.job_title} - {data.interview_round}",

                description=data.notes or "Interview",

                interview_date=str(data.interview_date),

                interview_time=data.interview_time.strftime("%H:%M"),

                interviewer_email=(
                    interviewer_record.email if interviewer_record else None
                ),

                interview_end_time=(
                    interview_end_time.strftime("%H:%M")
                    if interview_end_time else None
                ),

            )

            meeting_link = (
                result.get("meet_link")
                or result.get("calendar_link")
                or ""
            )

        except Exception as e:

            print(e)

    interview = Interview(

        candidate_id=data.candidate_id,

        screening_id=screening.id,

        job_title=data.job_title,

        interview_round=data.interview_round,

        interviewer=data.interviewer,

        interviewer_id=interviewer_id,

        auto_scheduled=getattr(data, "auto_scheduled", False),

        interview_date=data.interview_date,

        interview_time=data.interview_time,

        interview_end_time=interview_end_time,

        interview_mode=data.interview_mode,

        meeting_link=meeting_link,

        location=data.location,

        notes=data.notes,

        status="Scheduled"

    )

    db.add(interview)
    db.commit()
    db.refresh(interview)

    history = ScreeningHistory(

        screening_id=screening.id,

        candidate_id=data.candidate_id,

        status=f"{data.interview_round} Scheduled",

        decision="Scheduled",

        remarks=f"{data.interview_mode} interview scheduled"

    )
    
    db.add(history)
    db.commit()
    screening = db.query(Screening).filter(
    Screening.id == data.screening_id
    ).first()

    if screening:
        screening.ai_status = "Interview Scheduled"
    db.commit()
    db.refresh(interview)

    # Email + in-app notification for every round, not just Round 2.
    try:
        send_interview_scheduled_email(candidate, interview)
    except Exception as e:
        print("INTERVIEW SCHEDULED EMAIL ERROR:", e)

    try:
        _notify_candidate_interview(db, candidate, interview)
    except Exception as e:
        print("INTERVIEW SCHEDULED NOTIFICATION ERROR:", e)

    return interview


# ============================================================
# Eligible For Round 1 (Shortlisted, no interview yet)
# ============================================================

def get_eligible_for_round1(db: Session):

    all_screenings = (
        db.query(Candidate, Screening)
        .join(Screening, Candidate.id == Screening.candidate_id)
        .all()
    )

    # A candidate can be re-screened for the same job more than once (a new
    # Screening row is inserted each time rather than updating the old one).
    # Only the most recent screening per candidate+job represents their real
    # current status - older rows must not resurface a stale "Shortlisted"
    # result or create duplicate entries for the same application.
    latest_by_application = {}

    for candidate, screening in all_screenings:
        key = (candidate.id, screening.job_title)
        current = latest_by_application.get(key)

        is_newer = (
            not current
            or (screening.created_at or datetime.min)
            > (current[1].created_at or datetime.min)
            or (
                (screening.created_at or datetime.min)
                == (current[1].created_at or datetime.min)
                and screening.id > current[1].id
            )
        )

        if is_newer:
            latest_by_application[key] = (candidate, screening)

    result = []

    for candidate, screening in latest_by_application.values():

        if screening.ai_status != "Shortlisted":
            continue

        has_interview = (
            db.query(Interview)
            .filter(
                Interview.candidate_id == candidate.id,
                Interview.screening_id == screening.id,
            )
            .first()
        )

        if has_interview:
            continue

        result.append({
            "candidate_id": candidate.id,
            "screening_id": screening.id,
            "name": candidate.name,
            "email": candidate.email,
            "job_title": screening.job_title,
            "overall_score": screening.overall_score
        })

    return result


# ============================================================
# Eligible For Round 2 (Passed Round 1, no Round 2 yet)
# ============================================================

def get_eligible_for_round2(db: Session):

    round1_passed = (
        db.query(Interview)
        .filter(
            Interview.interview_round == "Round 1",
            Interview.status == "Passed"
        )
        .all()
    )

    result = []

    for interview in round1_passed:

        # A Failed or Cancelled Round 2 shouldn't block the candidate from
        # being scheduled again - only an active/passed Round 2 should.
        # Scoped by screening_id (this specific job application) - an active
        # Round 2 on a different job for the same candidate shouldn't hide
        # this job's Round 2 eligibility.
        has_round2 = (
            db.query(Interview)
            .filter(
                Interview.candidate_id == interview.candidate_id,
                Interview.screening_id == interview.screening_id,
                Interview.interview_round == "Round 2",
                Interview.status.notin_(["Cancelled", "Failed"]),
            )
            .first()
        )

        if has_round2:
            continue

        candidate = (
            db.query(Candidate)
            .filter(Candidate.id == interview.candidate_id)
            .first()
        )

        if not candidate:
            continue

        result.append({
            "candidate_id": candidate.id,
            "screening_id": interview.screening_id,
            "name": candidate.name,
            "email": candidate.email,
            "job_title": interview.job_title,
        })

    return result


# ============================================================
# All Interviews
# ============================================================

def get_all_interviews(db: Session):

    rows = (

        db.query(
            Interview,
            Candidate
        )

        .join(
            Candidate,
            Interview.candidate_id == Candidate.id
        )

        .order_by(

            Interview.interview_date.desc(),

            Interview.interview_time.desc()

        )

        .all()

    )

    result = []

    for interview, candidate in rows:

        result.append({

            "id": interview.id,

            "candidate_id": candidate.id,

            "candidate_name": candidate.name,

            "screening_id": interview.screening_id,

            "job_title": interview.job_title,

            "interview_round": interview.interview_round,

            "interviewer": interview.interviewer,

            "interviewer_id": interview.interviewer_id,

            "auto_scheduled": interview.auto_scheduled,

            "interview_date": interview.interview_date,

            "interview_time": interview.interview_time,

            "interview_end_time": interview.interview_end_time,

            "interview_mode": interview.interview_mode,

            "meeting_link": interview.meeting_link,

            "status": interview.status,

            "feedback": interview.feedback

        })

    return result


# ============================================================
# Eligible Candidates
# ============================================================

def get_interview_by_id(db: Session, interview_id: int):

    interview = (
        db.query(Interview)
        .filter(Interview.id == interview_id)
        .first()
    )

    return interview


# ============================================================
# Complete Interview
# ============================================================

def complete_interview(
    db: Session,
    interview_id: int,
    feedback: str = ""
):

    interview = get_interview_by_id(db, interview_id)

    if not interview:
        raise Exception("Interview not found.")

    interview.status = "Completed"

    interview.feedback = feedback

    history = ScreeningHistory(

        screening_id=interview.screening_id,

        candidate_id=interview.candidate_id,

        status=f"{interview.interview_round} Completed",

        decision="Completed",

        remarks=feedback

    )

    db.add(history)

    db.commit()

    db.refresh(interview)

    return interview


# ============================================================
# Auto-Schedule Next Round
# ============================================================
#
# Called from pass_interview() when a Round 1 interview is marked
# "Passed". Prefers keeping the SAME interviewer who ran Round 1 (for
# continuity) if they're still active and cover Round 2; otherwise
# falls back to the least-loaded active Round 2 interviewer. Finds
# their next open slot starting at least ROUND2_GAP_DAYS after the
# Round 1 date, books a fixed AUTO_SLOT_MINUTES-long block, and books
# it the same way a recruiter would from the UI -- so it shows up with
# a Meet link, triggers the existing round2_scheduled email, etc.
#
# Deliberately fails soft: if no Round 2 interviewer is configured, or
# the calendar check errors out, this just leaves the candidate at
# "Round 1 Passed" so a human can schedule Round 2 manually -- it never
# blocks or breaks the pass_interview flow itself.

class _AutoScheduleData:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


AUTO_SLOT_MINUTES = 60

# Minimum number of days that must fall between one round's interview
# date and the next round's, so Round 2 is never scheduled the very
# next day after Round 1.
ROUND2_GAP_DAYS = 2


def _add_minutes_to_time(t, minutes):
    """Adds `minutes` to a datetime.time and returns a datetime.time."""
    combined = datetime(2000, 1, 1, t.hour, t.minute)
    return (combined + timedelta(minutes=minutes)).time()


def _pick_round_interviewer(db: Session, interview_round: str, preferred_interviewer_id=None):
    """
    Prefers the interviewer passed in `preferred_interviewer_id` (e.g.
    whoever ran the candidate's previous round) as long as they're
    still active and assigned to this round -- keeps the same person
    running a candidate's interviews across rounds. Falls back to the
    normal least-loaded active interviewer for the round otherwise.
    """

    if preferred_interviewer_id:

        preferred = (
            db.query(Interviewer)
            .filter(
                Interviewer.id == preferred_interviewer_id,
                Interviewer.active == True,  # noqa: E712
                Interviewer.rounds.contains(interview_round),
            )
            .first()
        )

        if preferred:
            return preferred

    return get_next_interviewer(db, interview_round)


# ============================================================
# AI Scheduling Decision (tried first; deterministic logic below
# is the fallback if this doesn't return a usable, validated pick)
# ============================================================
#
# Gathers the real set of eligible interviewers for the round plus a
# few real open-slot options for each (computed the exact same way
# find_next_open_slot_db does, so nothing the AI sees is hypothetical),
# then asks the AI to choose one. The AI's choice is only ever accepted
# if it exactly matches one of the real options handed to it -- an AI
# response that's missing, malformed, or picks something not in that
# list is treated as a failure and the caller falls back to the plain
# least-loaded-interviewer + earliest-open-slot logic.

AI_SLOT_OPTIONS_PER_INTERVIEWER = 3


def _collect_slot_options_for_interviewer(
    db: Session,
    interviewer_id: int,
    after_date=None,
    min_gap_days=1,
    max_options=AI_SLOT_OPTIONS_PER_INTERVIEWER,
    search_days=14,
):
    """Same forward scan as find_next_open_slot_db, but collects up to
    `max_options` open (date, time) slots instead of stopping at the
    first one -- gives the AI a few real choices instead of exactly one."""

    today = datetime.now().date()
    earliest = today + timedelta(days=1)

    if after_date is not None:
        if hasattr(after_date, "date"):
            after_date = after_date.date()
        start_date = max(after_date + timedelta(days=min_gap_days), earliest)
    else:
        start_date = earliest

    day = datetime(start_date.year, start_date.month, start_date.day)
    options = []

    for _ in range(search_days):

        if len(options) >= max_options:
            break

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
                        options.append((day.strftime("%Y-%m-%d"), candidate_time))
                        if len(options) >= max_options:
                            break

        day += timedelta(days=1)

    return options


def _ai_pick_interviewer_and_slot(
    db: Session,
    interview_round: str,
    candidate_name: str = "",
    job_title: str = "",
    after_date=None,
    min_gap_days: int = 1,
    preferred_interviewer_id=None,
):
    """
    Asks the AI to pick which interviewer + open slot to book for this
    round, given the real set of eligible interviewers and a handful of
    real open-slot options for each. Returns (interviewer, date_str,
    time_str) on success, or None if the AI didn't return a usable /
    valid choice (no API keys configured, all providers down, bad JSON,
    or a pick that doesn't match a real option) -- callers should fall
    back to the deterministic logic in that case.
    """

    interviewers = (
        db.query(Interviewer)
        .filter(
            Interviewer.active == True,  # noqa: E712
            Interviewer.rounds.contains(interview_round),
        )
        .all()
    )

    if not interviewers:
        return None

    load = dict(
        db.query(Interview.interviewer_id, func.count(Interview.id))
        .filter(
            Interview.interviewer_id.isnot(None),
            Interview.status.notin_(["Cancelled", "Failed"]),
        )
        .group_by(Interview.interviewer_id)
        .all()
    )

    by_id = {}
    options_payload = []

    for interviewer in interviewers:

        slots = _collect_slot_options_for_interviewer(
            db,
            interviewer.id,
            after_date=after_date,
            min_gap_days=min_gap_days,
        )

        if not slots:
            continue

        by_id[interviewer.id] = interviewer

        options_payload.append({
            "interviewer_id": interviewer.id,
            "name": interviewer.name,
            "role": interviewer.role,
            "current_load": load.get(interviewer.id, 0),
            "is_previous_round_interviewer": interviewer.id == preferred_interviewer_id,
            "open_slots": [f"{d} {t}" for d, t in slots],
        })

    if not options_payload:
        return None

    prompt = (
        "You are scheduling a job interview. Pick the single best "
        "interviewer and time slot from the real options below.\n\n"
        f"Round: {interview_round}\n"
        f"Job title: {job_title}\n"
        f"Candidate: {candidate_name}\n\n"
        "Prefer the same interviewer who ran the candidate's previous "
        "round (is_previous_round_interviewer: true) if they have a "
        "workable open slot, for continuity. Otherwise prefer the "
        "interviewer with the lowest current_load, and the earliest "
        "reasonable open slot.\n\n"
        "Available interviewers and their real open slots (JSON):\n"
        f"{json.dumps(options_payload)}\n\n"
        "Respond with ONLY a JSON object, no other text:\n"
        '{"interviewer_id": <int>, "date": "YYYY-MM-DD", "time": "HH:MM"}\n'
        "The interviewer_id, date, and time MUST be copied exactly from "
        "one of the open_slots options above -- do not invent a slot."
    )

    decision = call_ai_json(prompt, temperature=0.2, default=None)

    if not decision:
        return None

    try:
        chosen_id = int(decision.get("interviewer_id"))
        chosen_date = str(decision.get("date"))
        chosen_time = str(decision.get("time"))
    except (TypeError, ValueError):
        return None

    interviewer = by_id.get(chosen_id)

    if not interviewer:
        return None

    # Never trust an LLM-picked date/time directly -- only accept it if
    # it's an exact match for one of the real slots we handed it.
    matching_option = next(
        (
            opt for opt in options_payload
            if opt["interviewer_id"] == chosen_id
            and f"{chosen_date} {chosen_time}" in opt["open_slots"]
        ),
        None,
    )

    if not matching_option:
        return None

    return interviewer, chosen_date, chosen_time


def auto_schedule_next_round(db: Session, interview):

    next_round = {
        "Round 1": "Round 2",
    }.get(interview.interview_round)

    if not next_round:
        return None

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == interview.candidate_id)
        .first()
    )

    interviewer = None
    slot = None

    # Tier 1: tool-calling agent (OpenAI Agents SDK) -- looks up real
    # interviewers/slots itself instead of being handed pre-gathered
    # options.
    try:
        agent_pick = run_scheduling_agent(
            db,
            next_round,
            candidate_name=candidate.name if candidate else "",
            job_title=interview.job_title,
            after_date=interview.interview_date,
            min_gap_days=ROUND2_GAP_DAYS,
            preferred_interviewer_id=interview.interviewer_id,
        )
    except Exception as e:
        print("[auto-schedule] Scheduling agent failed:", e)
        agent_pick = None

    # Tier 2: older single-shot decision (Groq -> Gemini -> OpenAI),
    # tried only if the agent didn't produce a usable pick.
    ai_pick = agent_pick

    if not ai_pick:
        try:
            ai_pick = _ai_pick_interviewer_and_slot(
                db,
                next_round,
                candidate_name=candidate.name if candidate else "",
                job_title=interview.job_title,
                after_date=interview.interview_date,
                min_gap_days=ROUND2_GAP_DAYS,
                preferred_interviewer_id=interview.interviewer_id,
            )
        except Exception as e:
            print("[auto-schedule] AI scheduling decision failed:", e)
            ai_pick = None

    if ai_pick:
        interviewer, slot_date, slot_time = ai_pick
        slot = (slot_date, slot_time)
    else:
        print(
            "[auto-schedule] Neither the agent nor the AI decision was "
            "usable -- falling back to rule-based scheduling."
        )

        interviewer = _pick_round_interviewer(
            db, next_round, preferred_interviewer_id=interview.interviewer_id
        )

        if not interviewer:
            print(
                f"[auto-schedule] No active interviewer configured for "
                f"{next_round} -- skipping, schedule manually."
            )
            return None

        try:
            slot = find_next_open_slot_db(
                db,
                interviewer.id,
                after_date=interview.interview_date,
                min_gap_days=ROUND2_GAP_DAYS,
            )
        except Exception as e:
            print("[auto-schedule] Availability check failed:", e)

    if not slot:
        print(
            f"[auto-schedule] No open slot found for {interviewer.name} "
            f"-- skipping, schedule manually."
        )
        return None

    slot_date, slot_time = slot

    start_time = datetime.strptime(slot_time, "%H:%M").time()

    data = _AutoScheduleData(
        candidate_id=interview.candidate_id,
        screening_id=interview.screening_id,
        job_title=interview.job_title,
        interview_round=next_round,
        interviewer=interviewer.name,
        interviewer_id=interviewer.id,
        interview_date=datetime.strptime(slot_date, "%Y-%m-%d").date(),
        interview_time=start_time,
        interview_end_time=_add_minutes_to_time(start_time, AUTO_SLOT_MINUTES),
        interview_mode="Google Meet",
        location=None,
        notes=(
            f"Auto-scheduled by AI {ROUND2_GAP_DAYS} days after Round 1 "
            f"({interview.interview_date}) was passed."
        ),
        auto_scheduled=True,
    )

    try:
        return create_interview(db, data)
    except Exception as e:
        # Most likely cause: an active Round 2 interview already exists
        # for this candidate (create_interview guards against dupes).
        print("[auto-schedule] Could not create Round 2 interview:", e)
        return None


# ============================================================
# Auto-Schedule Round 1
# ============================================================
#
# Called right after HR approves an application (screening.ai_status
# becomes "Shortlisted"). Picks the least-loaded active Round 1
# interviewer, finds their next open slot (starting tomorrow), and
# books a fixed AUTO_SLOT_MINUTES-long block -- same fail-soft
# behaviour as auto_schedule_next_round: any problem just leaves the
# candidate shortlisted for a human to schedule manually.

def auto_schedule_round1(db: Session, candidate, screening):

    if not candidate or not screening:
        return None

    interviewer = None
    slot = None

    # Tier 1: tool-calling agent (OpenAI Agents SDK).
    try:
        agent_pick = run_scheduling_agent(
            db,
            "Round 1",
            candidate_name=candidate.name,
            job_title=screening.job_title,
        )
    except Exception as e:
        print("[auto-schedule] Scheduling agent failed:", e)
        agent_pick = None

    # Tier 2: older single-shot decision (Groq -> Gemini -> OpenAI).
    ai_pick = agent_pick

    if not ai_pick:
        try:
            ai_pick = _ai_pick_interviewer_and_slot(
                db,
                "Round 1",
                candidate_name=candidate.name,
                job_title=screening.job_title,
            )
        except Exception as e:
            print("[auto-schedule] AI scheduling decision failed:", e)
            ai_pick = None

    if ai_pick:
        interviewer, slot_date, slot_time = ai_pick
        slot = (slot_date, slot_time)
    else:
        print(
            "[auto-schedule] Neither the agent nor the AI decision was "
            "usable -- falling back to rule-based scheduling."
        )

        interviewer = get_next_interviewer(db, "Round 1")

        if not interviewer:
            print(
                "[auto-schedule] No active interviewer configured for "
                "Round 1 -- skipping, schedule manually."
            )
            return None

        try:
            slot = find_next_open_slot_db(db, interviewer.id)
        except Exception as e:
            print("[auto-schedule] Availability check failed:", e)

    if not slot:
        print(
            f"[auto-schedule] No open slot found for {interviewer.name} "
            f"-- skipping, schedule manually."
        )
        return None

    slot_date, slot_time = slot

    start_time = datetime.strptime(slot_time, "%H:%M").time()

    data = _AutoScheduleData(
        candidate_id=candidate.id,
        screening_id=screening.id,
        job_title=screening.job_title,
        interview_round="Round 1",
        interviewer=interviewer.name,
        interviewer_id=interviewer.id,
        interview_date=datetime.strptime(slot_date, "%Y-%m-%d").date(),
        interview_time=start_time,
        interview_end_time=_add_minutes_to_time(start_time, AUTO_SLOT_MINUTES),
        interview_mode="Google Meet",
        location=None,
        notes="Auto-scheduled by AI after HR approval.",
        auto_scheduled=True,
    )

    try:
        return create_interview(db, data)
    except Exception as e:
        # Most likely cause: an active Round 1 interview already exists
        # for this candidate (create_interview guards against dupes).
        print("[auto-schedule] Could not create Round 1 interview:", e)
        return None


# ============================================================
# Pass Interview
# ============================================================

def pass_interview(
    db: Session,
    interview_id: int,
    feedback: str = ""
):

    interview = get_interview_by_id(db, interview_id)

    if not interview:
        raise Exception("Interview not found.")

    interview.status = "Passed"

    interview.feedback = feedback

    history = ScreeningHistory(

        screening_id=interview.screening_id,

        candidate_id=interview.candidate_id,

        status=f"{interview.interview_round} Passed",

        decision="Passed",

        remarks=feedback

    )

    db.add(history)

    db.commit()

    db.refresh(interview)

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == interview.candidate_id)
        .first()
    )

    screening = (
        db.query(Screening)
        .filter(Screening.id == interview.screening_id)
        .first()
    )

    if candidate:

        try:
            if interview.interview_round == "Round 1":

                send_round1_complete_email(candidate, interview.job_title)

                if screening:
                    screening.ai_status = "Round 1 Passed"
                    screening.decision = "Round 1 Passed"

                db.commit()

                auto_schedule_next_round(db, interview)

            elif interview.interview_round == "Round 2":

                send_round2_complete_email(candidate, interview.job_title)

                if screening:
                    screening.ai_status = "Round 2 Passed"
                    screening.decision = "Round 2 Passed"

                final_selection(
                    db,
                    interview.screening_id,
                    interview.candidate_id
                )

        except Exception as e:
            print("PASS INTERVIEW EMAIL ERROR:", e)

        db.commit()

    return interview


# ============================================================
# Fail Interview
# ============================================================

def fail_interview(
    db: Session,
    interview_id: int,
    feedback: str = ""
):

    interview = get_interview_by_id(db, interview_id)

    if not interview:
        raise Exception("Interview not found.")

    interview.status = "Failed"

    interview.feedback = feedback

    history = ScreeningHistory(

        screening_id=interview.screening_id,

        candidate_id=interview.candidate_id,

        status=f"{interview.interview_round} Failed",

        decision="Rejected",

        remarks=feedback

    )

    db.add(history)

    db.commit()

    db.refresh(interview)

    screening = (
        db.query(Screening)
        .filter(Screening.id == interview.screening_id)
        .first()
    )

    if screening:
        screening.ai_status = "Rejected"
        screening.decision = "Rejected"
        db.commit()

    return interview


# ============================================================
# Cancel Interview
# ============================================================

def cancel_interview(
    db: Session,
    interview_id: int
):

    interview = get_interview_by_id(db, interview_id)

    if not interview:
        raise Exception("Interview not found.")

    interview.status = "Cancelled"

    history = ScreeningHistory(

        screening_id=interview.screening_id,

        candidate_id=interview.candidate_id,

        status=f"{interview.interview_round} Cancelled",

        decision="Cancelled",

        remarks="Interview cancelled."

    )

    db.add(history)

    db.commit()

    db.refresh(interview)

    return interview


# ============================================================
# Reschedule Interview
# ============================================================

def reschedule_interview(
    db: Session,
    interview_id: int,
    interview_date,
    interview_time,
    interviewer,
    interviewer_id=None,
    interview_end_time=None,
):

    interview = get_interview_by_id(db, interview_id)

    if not interview:
        raise Exception("Interview not found.")

    # Fall back to the interview's existing end time if a new one wasn't
    # supplied, so the block length carries over when only the
    # date/time/interviewer is changed.
    effective_end_time = (
        interview_end_time if interview_end_time is not None
        else interview.interview_end_time
    )

    if effective_end_time is not None and effective_end_time <= interview_time:
        raise HTTPException(
            status_code=400,
            detail="Interview end time (To) must be after the start time (From).",
        )

    # Overlap / daily-cap check for the full From-To window against our
    # own interview table, excluding this interview's own current row so
    # moving it to the same slot it's already in doesn't false-positive
    # against itself.
    check_id = interviewer_id if interviewer_id else interview.interviewer_id

    if check_id:
        check_interviewer_slot(
            db,
            check_id,
            interview_date,
            interview_time,
            end_time=effective_end_time,
            exclude_interview_id=interview_id,
        )

    interview.interview_date = interview_date
    interview.interview_time = interview_time
    interview.interview_end_time = effective_end_time
    interview.interviewer = interviewer

    if interviewer_id is not None:
        interview.interviewer_id = interviewer_id

    interview.status = "Rescheduled"

    history = ScreeningHistory(

        screening_id=interview.screening_id,

        candidate_id=interview.candidate_id,

        status=f"{interview.interview_round} Rescheduled",

        decision="Rescheduled",

        remarks="Interview date updated."

    )

    db.add(history)

    db.commit()

    db.refresh(interview)

    candidate = (
        db.query(Candidate)
        .filter(Candidate.id == interview.candidate_id)
        .first()
    )

    try:
        send_interview_scheduled_email(candidate, interview, rescheduled=True)
    except Exception as e:
        print("INTERVIEW RESCHEDULED EMAIL ERROR:", e)

    try:
        _notify_candidate_interview(db, candidate, interview, rescheduled=True)
    except Exception as e:
        print("INTERVIEW RESCHEDULED NOTIFICATION ERROR:", e)

    return interview


# ============================================================
# Final Selection
# ============================================================

def final_selection(
    db: Session,
    screening_id: int,
    candidate_id: int
):

    screening = (
        db.query(Screening)
        .filter(Screening.id == screening_id)
        .first()
    )

    if not screening:
        raise Exception("Screening not found.")

    screening.ai_status = "Selected"
    screening.decision = "Selected"

    history = ScreeningHistory(

        screening_id=screening_id,

        candidate_id=candidate_id,

        status="Final Selected",

        decision="Selected",

        remarks="Candidate selected after interview process."

    )

    db.add(history)

    db.commit()

    db.refresh(screening)

    return screening

