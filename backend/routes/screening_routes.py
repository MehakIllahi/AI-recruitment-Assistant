from fastapi import APIRouter
from pydantic import BaseModel

from ai.matcher import match_candidates

router = APIRouter(
    prefix="/screening",
    tags=["Screening"]
)


class JD(BaseModel):
    jd: str


# ------------------------
# AI Screening
# ------------------------
@router.post("/screen")
def screen_candidates(data: JD):
    return match_candidates(data.jd)
