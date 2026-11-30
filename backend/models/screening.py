from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Float
from sqlalchemy import Boolean
from sqlalchemy import Text
from sqlalchemy import ForeignKey
from sqlalchemy.sql import func
from sqlalchemy import DateTime


from sqlalchemy.orm import relationship

from config.database import Base


class Screening(Base):

    __tablename__ = "screenings"

    id = Column(Integer, primary_key=True)

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id")
    )

    job_description = Column(Text)

    faiss_score = Column(Float)

    skills_score = Column(Float)

    experience_score = Column(Float)

    education_score = Column(Float)

    resume_score = Column(Float)

    ai_score = Column(Float)

    overall_score = Column(Float)

    ai_status = Column(String)

    decision = Column(String)

    shortlisted = Column(Boolean, default=False)

    email_sent = Column(Boolean, default=False)

    email_type = Column(String)

    strengths = Column(Text)

    weaknesses = Column(Text)

    missing_skills = Column(Text)

    job_title = Column(String(255))
    
    matching_skills = Column(Text)

    recommendation = Column(Text)

    analysis = Column(Text)

    score_reason = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    candidate = relationship(
    "Candidate",
    back_populates="screenings"
)


