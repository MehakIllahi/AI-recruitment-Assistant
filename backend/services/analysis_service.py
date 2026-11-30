from services.ai_client import call_ai_json


def generate_analysis(candidate, jd, score_breakdown):

    prompt = f"""
You are an Expert Senior Technical Recruiter with 15+ years of hiring experience.

Analyze how well this candidate matches the Job Description.

==================================================
JOB DESCRIPTION
==================================================

{jd}

==================================================
CANDIDATE
==================================================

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

==================================================
CURRENT HYBRID SCORES
==================================================

FAISS Score:
{score_breakdown["faiss"]}

Skill Score:
{score_breakdown["skills"]}

Experience Score:
{score_breakdown["experience"]}

Education Score:
{score_breakdown["education"]}

Resume Score:
{score_breakdown["resume"]}

Current Overall Score:
{score_breakdown["final"]}

==================================================

Evaluate the candidate like an ATS system.

The AI Score has already been calculated during screening.

AI Score:
{candidate.ai_score}

Do NOT generate another score.

Only explain:

1. Why this score was assigned
2. Recommendation
3. Skill match
4. Missing skills
5. Strengths
6. Weaknesses
7. Resume feedback
8. Overall summary

The AI Score has already been calculated.

Do NOT calculate another score.

Instead explain:

- why the candidate received this score
- which skills matched
- which skills are missing
- recommendation
- strengths
- weaknesses
- resume quality
- overall summary

Use this exact format:

{{
  "recommendation": "",
  "score_reason": "",
  "faiss_analysis": "",
  "skills_analysis": "",
  "experience_analysis": "",
  "education_analysis": "",
  "resume_feedback": "",
  "strengths": [],
  "weaknesses": [],
  "matching_skills": [],
  "missing_skills": [],
  "summary": ""
}}

Rules:


1. recommendation must be exactly one of:

Shortlist

HR Review

Reject

2. Return ONLY JSON.

3. No markdown.

4. No explanation outside JSON.
"""

    fallback = {
        "recommendation": "HR Review",
        "score_reason": "AI parsing failed",
        "faiss_analysis": "",
        "skills_analysis": "",
        "experience_analysis": "",
        "education_analysis": "",
        "resume_feedback": "",
        "strengths": [],
        "weaknesses": [],
        "matching_skills": [],
        "missing_skills": [],
        "interview_questions": [],
        "summary": "AI response parsing failed."
    }

    result = call_ai_json(prompt, temperature=0.2, default=fallback)

    print("\n========== AI RESPONSE ==========")
    print(result)
    print("=================================\n")

    return result
  