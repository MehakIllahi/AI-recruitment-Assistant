import re


def calculate_skill_score(candidate_skills, jd):

    if not candidate_skills:
        return 0

    candidate = set(
        skill.strip().lower()
        for skill in candidate_skills.split(",")
        if skill.strip()
    )

    jd_words = set(
        word.lower()
        for word in re.findall(r"[A-Za-z+#.]+", jd)
    )

    matched = candidate.intersection(jd_words)

    if len(candidate) == 0:
        return 0

    return round((len(matched) / len(candidate)) * 100, 2)


def calculate_experience_score(candidate_exp, jd):

    candidate = re.search(r"\d+", str(candidate_exp))

    required = re.search(r"(\d+)\s*\+?\s*(year|years)", jd, re.I)

    if not candidate:
        return 50

    candidate_years = int(candidate.group())

    if required:
        required_years = int(required.group(1))
    else:
        required_years = 0

    if candidate_years >= required_years:
        return 100

    return round(
        (candidate_years / max(required_years, 1)) * 100,
        2
    )


def calculate_education_score(candidate_education, jd):

    if not candidate_education:
        return 50

    if candidate_education.lower() in jd.lower():
        return 100

    return 70


def calculate_resume_score(resume):

    score = 0

    if not resume:
        return 0

    resume = resume.lower()

    if len(resume) > 500:
        score += 20

    if "project" in resume:
        score += 20

    if "experience" in resume:
        score += 20

    if "education" in resume:
        score += 20

    if "skill" in resume:
        score += 20

    return score

def calculate_final_score(
    faiss,
    skills,
    experience,
    education,
    resume,
    ai
):

    final = (

        faiss * 0.25 +

        skills * 0.20 +

        experience * 0.15 +

        education * 0.05 +

        resume * 0.10 +

        ai * 0.25

    )

    return round(final, 2)
