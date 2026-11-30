from services.ai_client import call_ai_json


def _skills_list(value: str):
    if not value:
        return []
    return [s.strip() for s in value.split(",") if s.strip()]


def _field(obj, key):
    """`application` is normally a SQLAlchemy Application row, but the
    "why this score" preview (before a candidate has applied) only has a
    plain scores dict — support both without duplicating this module."""
    if isinstance(obj, dict):
        return obj.get(key)
    return getattr(obj, key, None)


def _fallback_analysis(candidate, job, application, audience: str) -> dict:
    """Used if every AI provider fails. Built directly from data we already
    have so the person still sees a structured, useful breakdown instead of
    an error message."""

    matched = _skills_list(_field(application, "matching_skills"))
    missing = _skills_list(_field(application, "missing_skills"))
    score = _field(application, "overall_score") or 0

    if score >= 60:
        recommendation = "Proceed to Interview"
    elif score >= 40:
        recommendation = "Borderline - HR Review"
    else:
        recommendation = "Not a Fit"

    return {
        "score_reason": (
            f"Overall match score of {score}% is based on skills match, experience, "
            f"education, resume quality and semantic fit against the job description."
        ),
        "matched_skills": matched,
        "missing_skills": missing,
        "strengths": matched[:3] if matched else [],
        "risks": missing[:3] if missing else [],
        "recommendation": recommendation,
        "advice": (
            "Address the missing skills above to improve future match scores."
            if audience == "candidate"
            else "Review the missing skills above before making a final call."
        ),
        "summary": "Detailed AI analysis is temporarily unavailable, so this is a data-only breakdown.",
    }


def _generate(candidate, job, application, audience: str) -> dict:
    role_instructions = (
        """You are an expert technical recruiter briefing a hiring manager on one candidate.
Be direct and evaluative. Focus on hiring risk and fit for THIS role."""
        if audience == "hr"
        else
        """You are a supportive career coach explaining a job-match result directly to the candidate (write in second person, "you").
Be encouraging but honest, and give concrete next steps."""
    )

    advice_instruction = (
        "2-3 sentences of concrete next steps for the candidate to improve their chances"
        if audience == "candidate"
        else "2-3 sentences of concrete guidance for HR on what to probe in the next round or why to pass"
    )

    prompt = f"""
{role_instructions}

Job Title: {job.title}
Job Description: {job.description}
Required Skills: {job.required_skills}

Candidate: {candidate.name}
Skills: {candidate.skills}
Experience: {candidate.experience}
Education: {candidate.education}

Score breakdown (0-100): FAISS semantic match {_field(application, 'faiss_score')}, Skills {_field(application, 'skills_score')}, Experience {_field(application, 'experience_score')}, Education {_field(application, 'education_score')}, Resume quality {_field(application, 'resume_score')}, AI score {_field(application, 'ai_score')}, Overall {_field(application, 'overall_score')}
Matching skills already computed: {_field(application, 'matching_skills')}
Missing skills already computed: {_field(application, 'missing_skills')}

Do NOT invent a different overall score - explain the score given above.

Return ONLY a JSON object, no markdown, in exactly this shape:

{{
  "score_reason": "2-3 sentences on why the candidate got this score, referencing the breakdown above",
  "matched_skills": ["skill1", "skill2"],
  "missing_skills": ["skillA", "skillB"],
  "strengths": ["short phrase", "short phrase"],
  "risks": ["short phrase", "short phrase"],
  "recommendation": "one of: Proceed to Interview | Borderline - HR Review | Not a Fit",
  "advice": "{advice_instruction}",
  "summary": "1-2 sentence overall takeaway"
}}

Rules:
- matched_skills and missing_skills should mostly reuse the already-computed lists above (split on commas), reworded only if needed for clarity.
- Keep every list item short (2-6 words).
- recommendation must be exactly one of the three options given.
- Return ONLY the JSON object, nothing else.
"""

    fallback = _fallback_analysis(candidate, job, application, audience)
    result = call_ai_json(prompt, temperature=0.3, default=fallback)

    # Guard against a malformed/partial AI response - fill in anything missing
    # from the data-driven fallback so the UI never has to handle undefined fields.
    for key, value in fallback.items():
        if key not in result or result[key] in (None, "", []):
            result[key] = value

    return result


def generate_hr_analysis(candidate, job, application) -> dict:
    return _generate(candidate, job, application, "hr")


def generate_candidate_analysis(candidate, job, application) -> dict:
    return _generate(candidate, job, application, "candidate")


def generate_preview_analysis(candidate, job, scores: dict) -> dict:
    """Same candidate-facing analysis, but for a "Check AI Score" preview
    that hasn't turned into an Application row yet."""
    return _generate(candidate, job, scores, "candidate")
