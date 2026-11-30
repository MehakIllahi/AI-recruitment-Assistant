from datetime import date
from typing import Optional

from pydantic import BaseModel


class OfferGenerateRequest(BaseModel):
    salary: str
    joining_date: date
    hr_name: Optional[str] = "HR Team"


class OfferLetterResponse(BaseModel):
    id: int
    candidate_id: int
    screening_id: int
    job_title: Optional[str] = None
    salary: Optional[str] = None
    joining_date: Optional[date] = None
    hr_name: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None

    class Config:
        from_attributes = True
