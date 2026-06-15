"""
Compatibility helpers for older imports.

The project brief forbids using an LLM to select or fabricate job/internship
data, so the job-fetching functions intentionally return no records. Live
opportunities are fetched by real_job_fetcher.py through Adzuna only.
"""


def fetch_jobs_with_groq(skill, domain, count=5):
    """Deprecated: LLM-generated job data is disabled by design."""
    return []


def fetch_internships_with_groq(skill, count=5):
    """Deprecated: LLM-generated internship data is disabled by design."""
    return []


def validate_and_correct_name_with_groq(extracted_name, user_provided_name=None):
    """Compatibility wrapper that validates names locally without API calls."""
    user_name = str(user_provided_name or "").strip()
    resume_name = str(extracted_name or "").strip()

    if user_name:
        return {
            "name": user_name,
            "confidence": 0.95,
            "source": "user_provided",
            "match": bool(resume_name and resume_name.lower() == user_name.lower()),
        }

    if resume_name and resume_name.lower() != "not found":
        return {
            "name": resume_name,
            "confidence": 0.80,
            "source": "resume_extracted",
            "match": None,
        }

    return {
        "name": "Not Found",
        "confidence": 0.0,
        "source": "not_found",
        "match": None,
    }
