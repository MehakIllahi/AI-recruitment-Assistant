from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Time,
    Text,
    ForeignKey,
    DateTime,
    Boolean,
    func,
)

from sqlalchemy.orm import relationship

from config.database import Base


class Interview(Base):

    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False
    )

    screening_id = Column(
        Integer,
        ForeignKey("screenings.id"),
        nullable=False
    )

    job_title = Column(String(255))

    interview_round = Column(String(50))      # Round 1, Round 2, HR Round

    interviewer = Column(String(255))

    interviewer_id = Column(
        Integer,
        ForeignKey("interviewers.id"),
        nullable=True
    )

    # True when this row was created by the auto-scheduling flow
    # (Round 1 passed -> Round 2 booked automatically) rather than a
    # human picking a date/time in the UI.
    auto_scheduled = Column(Boolean, default=False)

    interview_date = Column(Date)

    interview_time = Column(Time)             # Start time ("From")

    interview_end_time = Column(Time, nullable=True)   # End time ("To")

    interview_mode = Column(String(50))       # Google Meet / Offline

    meeting_link = Column(Text)

    calendar_event_id = Column(String, nullable=True)
    
    location = Column(Text)

    notes = Column(Text)

    status = Column(
        String(50),
        default="Scheduled"
    )
    # Scheduled | Completed | Passed | Failed | Cancelled

    feedback = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    candidate = relationship("Candidate")

    screening = relationship("Screening")

    interviewer_ref = relationship("Interviewer")