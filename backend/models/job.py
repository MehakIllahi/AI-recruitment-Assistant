from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from config.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    required_skills = Column(String)
    experience = Column(String)

    # --- added for job CRUD / candidate portal ---
    location = Column(String, default="")
    department = Column(String, default="")
    status = Column(String, default="open")  # open / closed
    posted_by = Column(Integer, nullable=True)  # HR user id
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
