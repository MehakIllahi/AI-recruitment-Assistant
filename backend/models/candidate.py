from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Float
from sqlalchemy import Boolean
from sqlalchemy import Text
from sqlalchemy.orm import relationship
from config.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String)

    email = Column(String)

    phone = Column(String)

    skills = Column(Text)

    experience = Column(String)

    education = Column(String)

    summary = Column(Text)

    resume_text = Column(Text)

    resume_filename = Column(String)

    # ----------------------------
    # AI Screening
    # ----------------------------

    score = Column(Float, default=0)

    ai_status = Column(String, default="Pending")

    shortlisted = Column(Boolean, default=False)

    email_sent = Column(Boolean, default=False)

    email_type = Column(String, default="")

    hr_status = Column(String, default="Pending")

    decision = Column(String, default="Pending")

    # ----------------------------
    # Hybrid Scores
    # ----------------------------

    faiss_score = Column(Float, default=0)

    skills_score = Column(Float, default=0)

    experience_score = Column(Float, default=0)

    education_score = Column(Float, default=0)

    resume_score = Column(Float, default=0)

    ai_score = Column(Float, default=0)

    overall_score = Column(Float, default=0)


        # ----------------------------
    # AI Analysis
    # ----------------------------

    strengths = Column(Text)

    weaknesses = Column(Text)

    missing_skills = Column(Text)

    matching_skills = Column(Text)

    recommendation = Column(Text)

    analysis = Column(Text)

    score_reason = Column(Text)

    faiss_analysis = Column(Text)

    skills_analysis = Column(Text)

    experience_analysis = Column(Text)

    education_analysis = Column(Text)

    resume_feedback = Column(Text)
    screenings = relationship(
    "Screening",
    back_populates="candidate"
    
)