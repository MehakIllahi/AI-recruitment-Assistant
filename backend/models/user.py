from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func

from config.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String)

    email = Column(String, unique=True, index=True, nullable=False)

    password_hash = Column(String, nullable=False)

    # "candidate" or "hr"
    role = Column(String, nullable=False, default="candidate")

    is_active = Column(Boolean, default=True)

    # For candidates: link to their most recent parsed Candidate profile row
    candidate_id = Column(Integer, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
