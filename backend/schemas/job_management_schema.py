from pydantic import BaseModel
from typing import Optional


class JobCreate(BaseModel):
    title: str
    description: str
    required_skills: str = ""
    experience: str = ""
    location: str = ""
    department: str = ""


class JobUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[str] = None
    experience: Optional[str] = None
    location: Optional[str] = None
    department: Optional[str] = None
    status: Optional[str] = None


class GenerateJDRequest(BaseModel):
    title: str
    department: str = ""
    experience: str = ""
    key_skills: str = ""
