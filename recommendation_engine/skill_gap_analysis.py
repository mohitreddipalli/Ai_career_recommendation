"""
Skill Gap Analysis
Compares a student's skills with the skills required by top recommendations
and returns the missing skills (the gap).
"""

def identify_skill_gaps(student_skills: list, required_skills: list) -> list:
    """Return list of skills the student is missing."""
    student_set = set(s.lower().strip() for s in student_skills)
    required_set = set(r.lower().strip() for r in required_skills)
    return list(required_set - student_set)

def format_skill_gap_report(role_title: str, gaps: list) -> dict:
    """Return a structured skill gap report for one role."""
    return {
        "role": role_title,
        "missing_skills": gaps,
        "gap_count": len(gaps)
    }
