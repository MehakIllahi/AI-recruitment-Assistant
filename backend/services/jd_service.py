from services.ai_client import call_ai


def generate_job_description(title: str, department: str = "", experience: str = "", key_skills: str = "") -> str:
    prompt = f"""
You are an expert technical recruiter writing a job description.

Job Title: {title}
Department: {department}
Experience required: {experience}
Key skills: {key_skills}

Write a clear, professional job description with these sections:
- About the role (2-3 sentences)
- Responsibilities (bullet points)
- Requirements (bullet points, include the key skills naturally)
- Nice to have (bullet points)

Return plain text only. No markdown symbols like ** or #.
"""

    try:
        return call_ai(prompt, temperature=0.4).strip()
    except Exception as e:
        print("JD generation error:", e)
        return (
            f"About the role\nWe are hiring a {title} to join our {department or 'team'}.\n\n"
            f"Requirements\n- {experience} experience\n- Skills: {key_skills}"
        )
