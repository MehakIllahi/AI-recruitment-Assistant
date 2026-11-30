from datetime import date, time
from typing import Optional

from pydantic import BaseModel


class InterviewCreate(BaseModel):
    candidate_id: int
    screening_id: Optional[int] = None
    job_title: str
    interview_round: str
    interviewer: str
    interviewer_id: Optional[int] = None
    interview_date: date
    interview_time: time
    interview_end_time: Optional[time] = None
    interview_mode: str
    location: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class InterviewResponse(BaseModel):
    id: int
    candidate_id: int
    screening_id: int
    job_title: Optional[str] = None
    interview_round: Optional[str] = None
    interviewer: Optional[str] = None
    interviewer_id: Optional[int] = None
    auto_scheduled: Optional[bool] = None
    interview_date: Optional[date] = None
    interview_time: Optional[time] = None
    interview_end_time: Optional[time] = None
    interview_mode: Optional[str] = None
    meeting_link: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None
    feedback: Optional[str] = None

    class Config:
        from_attributes = True


class InterviewerCreate(BaseModel):
    name: str
    email: str
    role: Optional[str] = None
    rounds: str = "Round 1,Round 2"
    active: bool = True

    class Config:
        from_attributes = True


class InterviewerResponse(BaseModel):
    id: int
    name: str
    email: str
    role: Optional[str] = None
    rounds: Optional[str] = None
    active: Optional[bool] = None

    class Config:
        from_attributes = True


class AvailableSlot(BaseModel):
    date: date
    time: time
