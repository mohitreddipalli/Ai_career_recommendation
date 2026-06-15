import requests
from .job_skill_extractor import extract_skills_from_text
from .config import get_settings

BASE_URL = "https://api.adzuna.com/v1/api/jobs/in/search"


def fetch_jobs(query="python developer", pages=3, results_per_page=20):
    settings = get_settings()

    if not settings.has_adzuna:
        return []

    all_jobs = []
    pages = int(pages)

    for page in range(1, pages + 1):

        url = (
            f"{BASE_URL}/{page}"
            f"?app_id={settings.adzuna_app_id}"
            f"&app_key={settings.adzuna_app_key}"
            f"&what={query}"
            f"&results_per_page={results_per_page}"
            f"&content-type=application/json"
        )

        response = requests.get(url, timeout=20)

        if response.status_code != 200:
            continue

        data = response.json()

        for item in data.get("results", []):

            title = item.get("title", "")
            description = item.get("description", "")

            full_text = title + " " + description

            skills = extract_skills_from_text(full_text)

            all_jobs.append({
                "id": item.get("id"),
                "title": title,
                "company": item.get("company", {}).get("display_name", ""),
                "location": item.get("location", {}).get("display_name", ""),
                "description": description,
                "skills_required": skills,
                "domain": "Real World Job",
                "stipend": item.get("salary_max", 0),
                "duration": "N/A"
            })

    return all_jobs
