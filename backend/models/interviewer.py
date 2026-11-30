from sqlalchemy import Column, Integer, String, Boolean

from config.database import Base


class Interviewer(Base):

    __tablename__ = "interviewers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)

    email = Column(String(255), nullable=False, unique=True)

    # e.g. "Senior Backend Engineer", "HR Manager" -- shown in the UI
    role = Column(String(255))

    # Comma-separated rounds this person interviews for, e.g.
    # "Round 1,Round 2". Kept as a simple string to match this codebase's
    # existing style (interview_round is also a plain string, not an enum).
    rounds = Column(String(100), default="Round 1,Round 2")

    active = Column(Boolean, default=True)
