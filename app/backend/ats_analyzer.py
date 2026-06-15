import re


ATS_KEYWORDS = [
    "python",
    "java",
    "c++",
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "html",
    "css",
    "javascript",
    "typescript",
    "react",
    "next.js",
    "node.js",
    "express",
    "django",
    "flask",
    "fastapi",
    "git",
    "github",
    "linux",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "machine learning",
    "deep learning",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "numpy",
    "pandas",
    "power bi",
    "tableau",
    "data analysis",
    "api",
    "rest api"
]


def analyze_resume(text, skills):

    text = str(text).lower()

    keyword_hits = sum(
        1
        for keyword in ATS_KEYWORDS
        if keyword.lower() in text
    )

    keyword_match = round(
        (keyword_hits / len(ATS_KEYWORDS)) * 100,
        2
    )

    skill_score = min(
        len(skills) * 2.5,
        25
    )

    project_score = 15 if re.search(
        r"\b(project|projects)\b",
        text
    ) else 0

    experience_score = 15 if re.search(
        r"\b(experience|internship|internships|work experience)\b",
        text
    ) else 0

    education_score = 10 if re.search(
        r"\b(bachelor|btech|b\.tech|b\.e|degree|education|university|college)\b",
        text
    ) else 0

    certification_score = 10 if re.search(
        r"\b(certification|certified|certificate)\b",
        text
    ) else 0

    contact_score = 10

    if not re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    ):
        contact_score -= 5

    if not re.search(
        r"\+?\d[\d\s\-]{8,}",
        text
    ):
        contact_score -= 5

    ats_score = round(
        min(
            (keyword_match * 0.35)
            + skill_score
            + project_score
            + experience_score
            + education_score
            + certification_score
            + contact_score,
            100
        ),
        2
    )

    strengths = []

    if keyword_match >= 40:
        strengths.append(
            "Good ATS keyword coverage"
        )

    if skill_score >= 15:
        strengths.append(
            "Strong technical skills section"
        )

    if project_score:
        strengths.append(
            "Projects section detected"
        )

    if experience_score:
        strengths.append(
            "Experience section detected"
        )

    if certification_score:
        strengths.append(
            "Certifications detected"
        )

    improvements = []

    if keyword_match < 40:
        improvements.append(
            "Add more role-specific keywords"
        )

    if not project_score:
        improvements.append(
            "Add projects section"
        )

    if not experience_score:
        improvements.append(
            "Add internship/work experience"
        )

    if not certification_score:
        improvements.append(
            "Add certifications"
        )

    if contact_score < 10:
        improvements.append(
            "Ensure email and phone number are present"
        )

    return {
        "ats_score": ats_score,
        "keyword_match": keyword_match,
        "skill_score": round(skill_score, 2),
        "strengths": strengths,
        "improvements": improvements
    }