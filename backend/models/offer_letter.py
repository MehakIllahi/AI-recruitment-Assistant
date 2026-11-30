from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Date,
    ForeignKey,
    DateTime,
    func,
)

from sqlalchemy.orm import relationship

from config.database import Base


class OfferLetter(Base):

    __tablename__ = "offer_letters"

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

    salary = Column(String(100))

    joining_date = Column(Date)

    hr_name = Column(String(255))

    content = Column(Text)

    status = Column(
        String(50),
        default="Generated"
    )
    # Generated | Sent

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
