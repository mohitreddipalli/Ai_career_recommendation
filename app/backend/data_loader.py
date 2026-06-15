from pathlib import Path

import pandas as pd

from .config import get_settings


REQUIRED_COUNTS = {
    "internships": 200,
    "careers": 30,
    "learning_resources": 80,
}


def normalize_skills(skills):
    if not skills:
        return []
    if isinstance(skills, str):
        skills = skills.split(",")
    return sorted({str(skill).strip().lower() for skill in skills if str(skill).strip()})


def _read_csv(path):
    if not Path(path).exists():
        return pd.DataFrame()
    return pd.read_csv(path).fillna("")


def load_learning_resources(datasets_dir=None):
    settings = get_settings()
    base = Path(datasets_dir or settings.datasets_dir)
    df = _read_csv(base / "learning_resources.csv")
    resources = []

    for _, row in df.iterrows():
        resources.append(
            {
                "title": str(row.get("title", "")).strip(),
                "type": str(row.get("type", "")).strip(),
                "topic": str(row.get("topic", "")).strip().lower(),
                "url": str(row.get("url", "")).strip(),
                "level": str(row.get("level", "")).strip(),
            }
        )

    return [item for item in resources if item["title"] and item["topic"]]


def load_internships(datasets_dir=None):
    settings = get_settings()
    base = Path(datasets_dir or settings.datasets_dir)
    df = _read_csv(base / "internships.csv")
    records = []

    for index, row in df.iterrows():
        title = str(row.get("title", "")).strip()
        skills = normalize_skills(row.get("skills_required", ""))
        records.append(
            {
                "id": f"internship_{index}_{title}",
                "record_type": "internship",
                "title": title,
                "company": str(row.get("company", "")).strip(),
                "location": str(row.get("location", "")).strip(),
                "skills_required": skills,
                "domain": str(row.get("domain", "")).strip(),
                "stipend": str(row.get("stipend", "")).strip(),
                "duration": str(row.get("duration", "")).strip(),
                "description": f"{title}. Skills: {', '.join(skills)}",
            }
        )

    return [record for record in records if record["title"]]


def load_careers(datasets_dir=None):
    settings = get_settings()
    base = Path(datasets_dir or settings.datasets_dir)
    df = _read_csv(base / "careers.csv")
    records = []

    for index, row in df.iterrows():
        title = str(row.get("role_title", "")).strip()
        skills = normalize_skills(row.get("required_skills", ""))
        records.append(
            {
                "id": f"career_{index}_{title}",
                "record_type": "career",
                "title": title,
                "company": "Career Path",
                "location": "Flexible",
                "skills_required": skills,
                "domain": title,
                "average_salary": str(row.get("average_salary", "")).strip(),
                "growth_rate": str(row.get("growth_rate", "")).strip(),
                "related_roles": str(row.get("related_roles", "")).strip(),
                "description": str(row.get("description", "")).strip(),
            }
        )

    return [record for record in records if record["title"]]


def load_catalog_records(datasets_dir=None):
    return load_internships(datasets_dir) + load_careers(datasets_dir)


def resource_coverage_for_skills(missing_skills, resources=None):
    resources = resources if resources is not None else load_learning_resources()
    topics = {resource["topic"] for resource in resources}

    if not missing_skills:
        return 100.0

    covered = 0
    for skill in normalize_skills(missing_skills):
        if skill in topics or any(skill in topic or topic in skill for topic in topics):
            covered += 1

    return round((covered / len(missing_skills)) * 100, 2)


def validate_dataset_requirements(datasets_dir=None):
    internships = load_internships(datasets_dir)
    careers = load_careers(datasets_dir)
    resources = load_learning_resources(datasets_dir)

    counts = {
        "internships": len(internships),
        "careers": len(careers),
        "learning_resources": len(resources),
    }

    return {
        "counts": counts,
        "required": REQUIRED_COUNTS,
        "passed": {
            name: counts[name] >= REQUIRED_COUNTS[name]
            for name in REQUIRED_COUNTS
        },
    }


def ensure_catalog_loaded(collection_name="opportunities"):
    from .vector_db import ensure_records

    records = load_catalog_records()
    return ensure_records(records, collection_name)


def rebuild_catalog(collection_name="opportunities"):
    from .vector_db import upsert_records

    records = load_catalog_records()
    return upsert_records(records, collection_name)


def load_internship_dataset(csv_path):
    from .vector_db import upsert_records

    records = load_internships(Path(csv_path).parent)
    return upsert_records(records)
