"""
Real Job & Internship Fetcher.

Uses Adzuna when credentials are configured. It does not use an LLM to create,
select, or fabricate job/internship data, keeping the recommendation pipeline
compliant with the project brief and cheap to run.
"""

import requests

from .config import get_settings


class RealJobFetcher:
    """Fetch real, ongoing jobs and internships from configured providers."""

    ADZUNA_BASE_URL = "https://api.adzuna.com/v1/api/jobs"

    def __init__(self):
        self.settings = get_settings()
        self.timeout = 15

    def fetch_live_jobs_from_adzuna(self, query, location="India", pages=2):
        """Fetch current jobs from Adzuna. Returns [] when keys are absent."""
        if not self.settings.has_adzuna:
            return []

        jobs = []

        try:
            for page in range(1, pages + 1):
                url = f"{self.ADZUNA_BASE_URL}/in/search/{page}"
                params = {
                    "app_id": self.settings.adzuna_app_id,
                    "app_key": self.settings.adzuna_app_key,
                    "what": query,
                    "where": location,
                    "results_per_page": 50,
                }

                response = requests.get(url, params=params, timeout=self.timeout)
                if response.status_code != 200:
                    continue

                data = response.json()
                for item in data.get("results", []):
                    job_entry = {
                        "title": item.get("title", ""),
                        "company": item.get("company", {}).get("display_name", "Unknown"),
                        "location": item.get("location", {}).get("display_name", "Unknown"),
                        "url": item.get("redirect_url", ""),
                        "source": "Adzuna",
                        "salary": self._format_salary(
                            item.get("salary_min"),
                            item.get("salary_max"),
                        ),
                        "description": item.get("description", ""),
                        "posted_date": item.get("created", ""),
                        "status": "Active",
                        "type": "Job",
                    }
                    job_entry["skills_required"] = self._extract_skills(
                        job_entry["description"]
                    )
                    jobs.append(job_entry)
        except requests.RequestException:
            return jobs

        return jobs

    def _extract_skills(self, text):
        """Extract known configured skills from a job description."""
        if not text:
            return []

        from .config_loader import get_all_skills

        text_lower = text.lower()
        skills = []
        for skill in get_all_skills():
            if skill.lower() in text_lower:
                skills.append(skill)

        return skills[:10]

    def _format_salary(self, min_sal, max_sal):
        """Format salary range safely."""
        if not min_sal and not max_sal:
            return "Not Specified"
        if min_sal and max_sal:
            return f"INR {min_sal:,.0f} - INR {max_sal:,.0f}"
        if min_sal:
            return f"INR {min_sal:,.0f}+"
        if max_sal:
            return f"Up to INR {max_sal:,.0f}"
        return "Not Specified"

    def get_jobs_for_role(self, role, location="India", domain=""):
        """Get live jobs for a role from Adzuna only."""
        query = " ".join(part for part in [role, domain] if str(part).strip())
        jobs = self.fetch_live_jobs_from_adzuna(query or role, location, pages=2)

        seen_urls = set()
        unique_jobs = []
        for job in jobs:
            url = job.get("url", "")
            dedupe_key = url or f"{job.get('title')}|{job.get('company')}"
            if dedupe_key and dedupe_key not in seen_urls:
                seen_urls.add(dedupe_key)
                unique_jobs.append(job)

        return unique_jobs[:25]

    def get_internships_for_skill(self, skill, count=10):
        """Get live internships from Adzuna using an internship query."""
        internships = self.fetch_live_jobs_from_adzuna(
            f"{skill} internship",
            location="India",
            pages=1,
        )

        for item in internships:
            item["type"] = "Internship"
            item["duration"] = item.get("duration", "Not Specified")
            item["stipend"] = item.get("salary", "Not Specified")

        return internships[:count]


_fetcher = None


def get_real_job_fetcher():
    """Get or create the real job fetcher instance."""
    global _fetcher
    if _fetcher is None:
        _fetcher = RealJobFetcher()
    return _fetcher
