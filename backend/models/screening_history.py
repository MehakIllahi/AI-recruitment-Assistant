from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from config.database import Base


class ScreeningHistory(Base):

    __tablename__ = "screening_history"

    id = Column(Integer, primary_key=True)

    screening_id = Column(
        Integer,
        ForeignKey("screenings.id")
    )

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id")
    )

    status = Column(String)

    decision = Column(String)

    remarks = Column(String)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    screening = relationship("Screening")
    candidate = relationship("Candidate")