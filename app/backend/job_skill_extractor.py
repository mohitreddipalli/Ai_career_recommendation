import re

SKILL_KEYWORDS = [
    "python","java","javascript","react","node","django",
    "flask","aws","docker","kubernetes","sql","mongodb",
    "pandas","numpy","machine learning","deep learning",
    "tensorflow","pytorch","html","css"
]


def extract_skills_from_text(text):
    text = text.lower()
    found = []

    for skill in SKILL_KEYWORDS:
        if skill in text:
            found.append(skill)

    return list(set(found))