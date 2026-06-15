import requests
from .config import get_settings
from .config_loader import get_all_skills, get_all_domains, get_api_config, categorize_job_by_domain, is_internship


def extract_skills(description):
    """Extract skills from job description using dynamic skill database"""
    description = str(description).lower()
    skill_library = get_all_skills()
    found = []

    for skill in skill_library:
        if skill.lower() in description:
            found.append(skill)

    return list(set(found))


def fetch_live_jobs(
    query="python developer",
    country="in",
    pages=None,
    results_per_page=None,
):
    """Fetch live jobs from Adzuna API using dynamic configuration"""
    settings = get_settings()
    api_config = get_api_config("adzuna")

    if not settings.has_adzuna:
        return []

    # Use dynamic config values or defaults
    pages = pages or api_config.get("pages", 5)
    results_per_page = results_per_page or api_config.get("results_per_page", 50)
    timeout = api_config.get("timeout", 20)
    base_url = api_config.get("base_url", "https://api.adzuna.com/v1/api/jobs")

    jobs = []

    for page in range(1, pages + 1):
        url = f"{base_url}/{country}/search/{page}"

        params = {
            "app_id": settings.adzuna_app_id,
            "app_key": settings.adzuna_app_key,
            "results_per_page": results_per_page,
            "what": query,
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=timeout,
            )

            if response.status_code != 200:
                continue

            data = response.json()

            for item in data.get("results", []):
                description = item.get("description", "")
                skills = extract_skills(description)
                
                # Use dynamic domain categorization
                title = item.get("title", "")
                domain = categorize_job_by_domain({
                    "title": title,
                    "description": description
                })
                
                # Check if internship
                is_intern = is_internship({
                    "title": title,
                    "description": description
                })

                salary_min = item.get("salary_min")
                salary_max = item.get("salary_max")

                salary = "Not Available"
                if salary_min and salary_max:
                    salary = f"₹{salary_min:,.0f} - ₹{salary_max:,.0f}"

                jobs.append({
                    "id": item.get("id"),
                    "title": title or "N/A",
                    "company": item.get("company", {}).get("display_name", "Unknown"),
                    "location": item.get("location", {}).get("display_name", "N/A"),
                    "description": description,
                    "url": item.get("redirect_url", ""),
                    "skills_required": skills,
                    "domain": domain,
                    "salary": salary,
                    "duration": "Not Available",
                    "type": "Internship" if is_intern else "Job",
                })

        except requests.RequestException:
            continue

    return jobs
