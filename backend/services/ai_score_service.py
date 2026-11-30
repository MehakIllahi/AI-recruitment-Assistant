from services.ai_client import call_ai_json


def generate_ai_score(candidate, jd):

    prompt = f"""
You are an Expert Technical Recruiter.

Evaluate the candidate against the Job Description.

Job Description
---------------
{jd}

Candidate
---------------

Name:
{candidate.name}

Skills:
{candidate.skills}

Experience:
{candidate.experience}

Education:
{candidate.education}

Professional Summary:
{candidate.summary}

Resume:
{candidate.resume_text}

Give ONLY JSON.

{{
    "ai_score": 0
}}

Rules:

- Score must be between 0 and 100.
- Consider:
    - Skills
    - Experience
    - Education
    - Projects
    - Resume Quality
    - Job Fit
- Do NOT explain.
- Do NOT return markdown.
- Return ONLY JSON.
"""

    data = call_ai_json(prompt, temperature=0.2, default={})

    try:
        score = float(data.get("ai_score", 50))
    except (TypeError, ValueError):
        score = 50

    if score < 0:
        score = 0

    if score > 100:
        score = 100

    return score
