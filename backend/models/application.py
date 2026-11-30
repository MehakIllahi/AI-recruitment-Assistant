from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from config.database import Base


class Application(Base):
    """
    One row per candidate applying to one job.
    This is the single shared record both the candidate dashboard and the
    HR dashboard read from -- scores are calculated once (via ai/matcher.py)
    and stored here, so both sides always see the same numbers.
    """

    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), index=True)          # the candidate (User row)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), index=True)  # parsed resume profile
    job_id = Column(Integer, ForeignKey("jobs.id"), index=True)

    # Links this application into the shared screening pipeline (screenings /
    # screening_history / interviews / offer_letters all key off screening_id),
    # so once a candidate applies, HR's existing Interview + Offer Letter +
    # Timeline pages work for them automatically.
    screening_id = Column(Integer, ForeignKey("screenings.id"), nullable=True)

    resume_path = Column(String, nullable=True)

    # ---- shared hybrid score breakdown (same fields/weights as matcher.py) ----
    faiss_score = Column(Float, default=0)
    skills_score = Column(Float, default=0)
    experience_score = Column(Float, default=0)
    education_score = Column(Float, default=0)
    resume_score = Column(Float, default=0)
    ai_score = Column(Float, default=0)
    overall_score = Column(Float, default=0)

    recommendation = Column(String, default="")   # "Recommended" / "Not Recommended"
    matching_skills = Column(Text, default="")
    missing_skills = Column(Text, default="")

    # cached AI-written analysis, generated on demand, one per audience
    # so the same underlying scores get explained differently for each
    hr_analysis = Column(Text, nullable=True)
    candidate_analysis = Column(Text, nullable=True)

    # applied -> screening -> shortlisted/hr_review/rejected -> approved/rejected
    status = Column(String, default="applied")

    applied_at = Column(DateTime(timezone=True), server_default=func.now())
    decided_at = Column(DateTime(timezone=True), nullable=True)
