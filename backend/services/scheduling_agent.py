"""
Tool-calling interview-scheduling agent (OpenAI Agents SDK).

Unlike the older single-shot `_ai_pick_interviewer_and_slot()` in
interview_service.py (one prompt, pre-gathered options baked in), this
agent is handed real *tools* and decides for itself what to look up:
it calls `list_eligible_interviewers`, then `get_open_slots` for
whichever interviewer(s) it wants to consider, and only then commits
to a pick.

This is intentionally OpenAI-only (the Agents SDK doesn't support the
Groq/Gemini fallback the rest of this app uses), so it's the *first*
attempt, not the only one:

    1. This agent (real tool calls, OpenAI only)
    2. The older single-shot decision (_ai_pick_interviewer_and_slot,
       Groq -> Gemini -> OpenAI)
    3. Plain deterministic scheduling (least-loaded interviewer +
       next open slot)

Any failure here -- SDK not installed, no OPENAI_API_KEY, a run error,
or a final pick that doesn't match a real slot when re-checked --
returns None so the caller moves on to the next tier. Nothing here is
ever trusted blindly: the agent's final interviewer_id/date/time is
re-validated against the real schedule before being handed back.
"""

import os
from datetime import datetime, timedelta

from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from models.interview import Interview
from models.interviewer import Interviewer
from services.interviewer_service import (
    _active_interviews_on_date,
    _slot_bounds,
    _overlaps,
    CANDIDATE_TIMES,
    DAILY_CAP,
)

try:
    from agents import Agent, Runner, function_tool
    AGENTS_SDK_AVAILABLE = True
except ImportError:
    # `openai-agents` not installed -- run_scheduling_agent() will just
    # return None immediately and callers fall back to the next tier.
    AGENTS_SDK_AVAILABLE = False


class SchedulingDecision(BaseModel):
    interviewer_id: int
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    reasoning: str


def _real_open_slots(
    db: Session,
    interviewer_id: int,
    after_date=None,
    min_gap_days: int = 1,
    max_options: int = 5,
    search_days: int = 14,
):
    """Real open (date, time) slots for this interviewer, scanning
    forward the same way the deterministic scheduler does. Returns a
    list of 'YYYY-MM-DD HH:MM' strings."""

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
                        options.append(f"{day.strftime('%Y-%m-%d')} {candidate_time}")
                        if len(options) >= max_options:
                            break

        day += timedelta(days=1)

    return options


def run_scheduling_agent(
    db: Session,
    interview_round: str,
    candidate_name: str = "",
    job_title: str = "",
    after_date=None,
    min_gap_days: int = 1,
    preferred_interviewer_id=None,
):
    """
    Runs a tool-calling agent that picks an interviewer + slot for
    this round. Returns (interviewer, date_str, time_str) on success,
    or None if it couldn't produce a valid, real decision -- callers
    should fall back to the next tier in that case.
    """

    if not AGENTS_SDK_AVAILABLE:
        return None

    if not os.getenv("OPENAI_API_KEY"):
        return None

    # Populated by list_eligible_interviewers() below so we can map the
    # agent's chosen interviewer_id back to a real ORM object afterward.
    by_id = {}

    @function_tool
    def list_eligible_interviewers() -> list[dict]:
        """List active interviewers who can conduct this interview
        round, each with their current active-interview load (lower
        number = less busy) and whether they ran the candidate's
        previous round."""

        interviewers = (
            db.query(Interviewer)
            .filter(
                Interviewer.active == True,  # noqa: E712
                Interviewer.rounds.contains(interview_round),
            )
            .all()
        )

        load = dict(
            db.query(Interview.interviewer_id, func.count(Interview.id))
            .filter(
                Interview.interviewer_id.isnot(None),
                Interview.status.notin_(["Cancelled", "Failed"]),
            )
            .group_by(Interview.interviewer_id)
            .all()
        )

        result = []

        for interviewer in interviewers:
            by_id[interviewer.id] = interviewer
            result.append({
                "interviewer_id": interviewer.id,
                "name": interviewer.name,
                "role": interviewer.role,
                "current_load": load.get(interviewer.id, 0),
                "is_previous_round_interviewer": (
                    interviewer.id == preferred_interviewer_id
                ),
            })

        return result

    @function_tool
    def get_open_slots(interviewer_id: int) -> list[str]:
        """Return up to 5 real open interview slots (as
        'YYYY-MM-DD HH:MM' strings, weekdays only) for the given
        interviewer_id, respecting their existing bookings and daily
        interview cap. An empty list means no open slot was found in
        the search window -- try a different interviewer."""

        return _real_open_slots(
            db,
            interviewer_id,
            after_date=after_date,
            min_gap_days=min_gap_days,
        )

    agent = Agent(
        name="Interview Scheduler",
        instructions=(
            "You schedule job interviews for a recruiting team. Call "
            "list_eligible_interviewers first, then call get_open_slots "
            "for one or more candidates to see their real availability. "
            "Prefer the interviewer who ran the candidate's previous "
            "round (is_previous_round_interviewer: true) if they have "
            "an open slot, for continuity. Otherwise prefer whoever has "
            "the lowest current_load, and the earliest reasonable open "
            "slot. Only ever pick a date/time that was actually "
            "returned by get_open_slots for that interviewer -- never "
            "invent one. Finish by returning your final decision."
        ),
        tools=[list_eligible_interviewers, get_open_slots],
        output_type=SchedulingDecision,
    )

    try:
        result = Runner.run_sync(
            agent,
            (
                f"Schedule the {interview_round} interview for candidate "
                f"'{candidate_name}' applying to '{job_title}'."
            ),
        )
    except Exception as e:
        print("[scheduling-agent] Run failed:", e)
        return None

    decision = result.final_output

    if not isinstance(decision, SchedulingDecision):
        return None

    interviewer = by_id.get(decision.interviewer_id)

    if not interviewer:
        return None

    # Never trust the agent's picked slot directly -- re-check it
    # against the real, current schedule before handing it back.
    real_slots = _real_open_slots(
        db,
        interviewer.id,
        after_date=after_date,
        min_gap_days=min_gap_days,
    )

    if f"{decision.date} {decision.time}" not in real_slots:
        print(
            "[scheduling-agent] Final pick did not match a real open "
            "slot on re-check -- discarding."
        )
        return None

    return interviewer, decision.date, decision.time
