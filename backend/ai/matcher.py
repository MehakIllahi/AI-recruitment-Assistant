import re

import numpy as np

from ai.embedding import create_embedding
from ai.vector_store import search, candidate_ids
from services.ai_score_service import generate_ai_score
from config.database import SessionLocal
from models.candidate import Candidate
from models.screening import Screening
from models.screening_history import ScreeningHistory
from services.hybrid_score_service import (
    calculate_skill_score,
    calculate_experience_score,
    calculate_education_score,
    calculate_resume_score,
    calculate_final_score,
)


def match_candidates(jd):

    embedding = create_embedding(jd)

    if len(candidate_ids) == 0:
        return []

    distances, indices = search(
        embedding,
        k=len(candidate_ids)
    )

    db = SessionLocal()

    results = []

    try:

        for distance, index in zip(distances[0], indices[0]):

            if index == -1:
                continue

            candidate_id = candidate_ids[index]

            candidate = (
                db.query(Candidate)
                .filter(Candidate.id == candidate_id)
                .first()
            )

            if not candidate:
                continue

            # -------------------------
            # FAISS Score
            # -------------------------

            faiss_score = round(
                (1 / (1 + float(distance))) * 100,
                2
            )

            # -------------------------
            # Skill Score
            # -------------------------

            skills_score = calculate_skill_score(
                candidate.skills or "",
                jd
            )

            # -------------------------
            # Experience Score
            # -------------------------

            experience_score = calculate_experience_score(
                candidate.experience or "",
                jd
            )

            # -------------------------
            # Education Score
            # -------------------------

            education_score = calculate_education_score(
                candidate.education or "",
                jd
            )

            # -------------------------
            # Resume Score
            # -------------------------

            resume_score = calculate_resume_score(
                candidate.resume_text or ""
            )

            # -------------------------
            # AI Score
            # -------------------------

            ai_score = generate_ai_score(
                candidate,
                jd
            )

            # -------------------------
            # Final Hybrid Score
            # -------------------------

            overall_score = calculate_final_score(
                faiss_score,
                skills_score,
                experience_score,
                education_score,
                resume_score,
                ai_score
            )

            # -------------------------
            # Save Scores
            # -------------------------

            candidate.faiss_score = faiss_score
            candidate.skills_score = skills_score
            candidate.experience_score = experience_score
            candidate.education_score = education_score
            candidate.resume_score = resume_score
            candidate.ai_score = ai_score
            candidate.overall_score = overall_score
            candidate.score = overall_score

            # -------------------------
            # Status
            # -------------------------

            if overall_score >= 70:
                candidate.ai_status = "Shortlisted"
                candidate.shortlisted = True

            elif overall_score >= 50:
                candidate.ai_status = "HR Review"
                candidate.shortlisted = False

            else:
                candidate.ai_status = "Rejected"
                candidate.shortlisted = False
            job_title = extract_job_title(jd)

            print("Extracted Job Title:", job_title)
            print("JD First 200 chars:", jd[:200])
            screening = Screening(
                candidate_id=candidate.id,
                job_description=jd,
                job_title=extract_job_title(jd),
                faiss_score=faiss_score,
                skills_score=skills_score,
                experience_score=experience_score,
                education_score=education_score,
                resume_score=resume_score,
                ai_score=ai_score,
                overall_score=overall_score,

                ai_status=candidate.ai_status,
                shortlisted=candidate.shortlisted,

                decision="Pending",
                email_sent=False
            )



            db.add(screening)
            db.flush()
            history = ScreeningHistory(
                screening_id=screening.id,
                candidate_id=candidate.id,
                status=screening.ai_status,
                decision="Pending",
                remarks="AI Screening Completed"
                
            )

            db.add(history)
            db.commit()

            results.append(
                {
                    "id": candidate.id,
                    "name": candidate.name,
                    "email": candidate.email,
                    "phone": candidate.phone,
                    "skills": candidate.skills,
                    "experience": candidate.experience,

                    "score": overall_score,

                    "overall_score": overall_score,

                    "faiss_score": faiss_score,
                    "skills_score": skills_score,
                    "experience_score": experience_score,
                    "education_score": education_score,
                    "resume_score": resume_score,
                    "ai_score": ai_score,

                    "screening_id": screening.id,

                    "ai_status": screening.ai_status,

                    "shortlisted": screening.shortlisted,

                    "decision": screening.decision,

                    "email_sent": screening.email_sent,
                    

                }
            )

        return sorted(
            results,
            key=lambda x: x["overall_score"],
            reverse=True
        )

    finally:
        db.close()




def extract_job_title(job_description: str):

    if not job_description:
        return "Unknown"

    # Look for explicit labels first
    patterns = [
        r"Job\s*Title\s*:\s*(.+)",
        r"Position\s*:\s*(.+)",
        r"Role\s*:\s*(.+)",
        r"Designation\s*:\s*(.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, job_description, re.IGNORECASE)
        if match:
            return match.group(1).strip()

    # Otherwise inspect the first few lines
    lines = [
        line.strip()
        for line in job_description.splitlines()
        if line.strip()
    ]

    ignore = [
        "about",
        "company",
        "overview",
        "location",
        "experience",
        "salary",
        "responsibilities",
        "requirements",
        "job description",
    ]

    for line in lines[:5]:
        lower = line.lower()

        if any(word in lower for word in ignore):
            continue

        if len(line) < 80:
            return line

    return "Unknown"

# =====================================================
# Single candidate vs single job scoring
# (used by the candidate "apply" flow -- same weights/
# functions as match_candidates so both dashboards show
# the identical score for the same candidate+job pair)
# =====================================================

def score_resume_against_job(candidate, jd: str):
    candidate_embedding = create_embedding(candidate.resume_text or "")
    job_embedding = create_embedding(jd or "")

    c = np.array(candidate_embedding, dtype="float32")
    j = np.array(job_embedding, dtype="float32")

    denom = (np.linalg.norm(c) * np.linalg.norm(j)) or 1e-8
    cosine_sim = float(np.dot(c, j) / denom)

    # map cosine similarity (-1..1) to a 0..100 faiss-equivalent score
    faiss_score = round(max(0.0, min(1.0, (cosine_sim + 1) / 2)) * 100, 2)

    skills_score = calculate_skill_score(candidate.skills or "", jd)
    experience_score = calculate_experience_score(candidate.experience or "", jd)
    education_score = calculate_education_score(candidate.education or "", jd)
    resume_score = calculate_resume_score(candidate.resume_text or "")
    ai_score = generate_ai_score(candidate, jd)

    overall_score = calculate_final_score(
        faiss_score,
        skills_score,
        experience_score,
        education_score,
        resume_score,
        ai_score,
    )

    return {
        "faiss_score": faiss_score,
        "skills_score": skills_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "resume_score": resume_score,
        "ai_score": ai_score,
        "overall_score": overall_score,
    }
