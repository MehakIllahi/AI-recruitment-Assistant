import re

from services.ai_client import call_ai_json

# ============================
# Prompt
# ============================


def build_prompt(resume_text):

    return f"""
You are an expert HR AI.

Extract candidate information.

Return ONLY JSON.

{{
"name":"",
"email":"",
"phone":"",
"skills":"",
"experience":"",
"education":"",
"summary":""
}}

Rules:

1. Calculate total years of experience.

2. Extract all technical skills.

3. Extract highest education.

4. Write professional summary.

Resume:

{resume_text}
"""


# ============================
# Validate JSON
# ============================

def validate_json(data):

    keys = [
        "name",
        "email",
        "phone",
        "skills",
        "experience",
        "education",
        "summary"
    ]

    for key in keys:

        data.setdefault(key, "")

    return data


# ============================
# REGEX FALLBACK
# (used only if Groq, Gemini, and OpenAI all fail)
# ============================

def regex_extract(resume_text):

    print("Using Regex Fallback...")

    email = ""
    phone = ""
    experience = ""

    email_match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        resume_text
    )
    if email_match:
        email = email_match.group()

    phone_match = re.search(
        r"(\+91[- ]?)?[6-9]\d{9}",
        resume_text
    )
    if phone_match:
        phone = phone_match.group()

    exp_match = re.search(
        r"(\d+)\+?\s*(years|year)",
        resume_text,
        re.I
    )
    if exp_match:
        experience = exp_match.group()

    lines = resume_text.split("\n")
    name = ""
    for line in lines:
        line = line.strip()
        if len(line.split()) <= 4 and len(line) > 3:
            name = line
            break

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": "",
        "experience": experience,
        "education": "",
        "summary": ""
    }


# ============================
# MAIN FUNCTION
# ============================

def extract_candidate(resume_text):
    """Groq -> Gemini -> OpenAI (handled inside call_ai_json), then a
    regex-based best-effort extraction if every AI provider is down."""

    prompt = build_prompt(resume_text)

    data = call_ai_json(prompt, temperature=0.2, default=None)

    if not data:
        print("All AI Providers Failed")
        return regex_extract(resume_text)

    return validate_json(data)
