import re

ATS_SECTIONS = {
    "skills": 25,
    "projects": 25,
    "experience": 25,
    "education": 15,
    "keywords": 10
}


def score_resume(skills, raw_text=""):

    if not skills:
        return 0

    text = raw_text.lower()

    skill_score = min(len(skills) * 5, 40)

    project_score = 15 if "project" in text else 0
    experience_score = 15 if "experience" in text else 0
    education_score = 10 if "education" in text else 0

    keyword_hits = 0
    keywords = ["python", "ml", "ai", "data", "api", "sql"]

    for k in keywords:
        if k in text:
            keyword_hits += 1

    keyword_score = (keyword_hits / len(keywords)) * 20

    total = (
        skill_score +
        project_score +
        experience_score +
        education_score +
        keyword_score
    )

    return round(min(total, 100), 2)