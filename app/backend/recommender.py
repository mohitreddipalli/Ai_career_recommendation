from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

from .data_loader import load_learning_resources, resource_coverage_for_skills


def normalize_skills(skills):

    if not skills:
        return set()

    if isinstance(skills, str):
        skills = skills.split(",")

    return {
        str(skill).strip().lower()
        for skill in skills
        if str(skill).strip()
    }


def compute_skill_match(
    user_skills,
    job_skills
):

    user_set = normalize_skills(
        user_skills
    )

    job_set = normalize_skills(
        job_skills
    )

    if not job_set:
        return 0

    matched = len(
        user_set.intersection(
            job_set
        )
    )

    return round(
        (matched / len(job_set)) * 100,
        2
    )


def compute_learning_coverage(
    user_skills,
    job_skills,
    resources=None
):

    user_set = normalize_skills(
        user_skills
    )

    job_set = normalize_skills(
        job_skills
    )

    missing = sorted(job_set - user_set)
    return resource_coverage_for_skills(missing, resources)


def safe_similarity(
    a,
    b
):

    try:

        return float(
            cosine_similarity(
                [a],
                [b]
            )[0][0]
        )

    except:
        return 0.0


def compute_text_similarity(a, b):
    a = str(a or "").strip()
    b = str(b or "").strip()

    if not a or not b:
        return 0.0

    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform([a, b])
        return float(cosine_similarity(matrix[0], matrix[1])[0][0])
    except Exception:
        return 0.0


def compute_confidence(
    skill_match,
    similarity,
    goal_alignment,
    learning_coverage
):

    score = (

        (skill_match * 0.40)

        +

        ((similarity * 100) * 0.25)

        +

        ((goal_alignment * 100) * 0.20)

        +

        (learning_coverage * 0.15)

    )

    return round(
        score,
        2
    )


def rank_recommendations(
    user_profile,
    jobs,
    search_results,
    resources=None
):

    recommendations = []
    resources = resources if resources is not None else load_learning_resources()

    user_skills = user_profile.get(
        "skills",
        []
    )
    user_goal = user_profile.get(
        "goal",
        ""
    )

    ids = search_results.get(
        "ids",
        [[]]
    )[0]

    distances = search_results.get(
        "distances",
        [[]]
    )[0]

    similarity_map = {}

    for idx, job_id in enumerate(ids):

        try:

            similarity = max(
                0,
                1 - distances[idx]
            )

            similarity_map[
                str(job_id)
            ] = similarity

        except:
            similarity_map[
                str(job_id)
            ] = 0

    jobs_by_id = {
        str(job.get("id")): job
        for job in jobs
    }

    ranked_jobs = [
        jobs_by_id[str(job_id)]
        for job_id in ids
        if str(job_id) in jobs_by_id
    ]

    for job in ranked_jobs:

        job_id = str(
            job.get("id")
        )

        similarity = similarity_map.get(
            job_id,
            0
        )

        skill_match = compute_skill_match(
            user_skills,
            job.get(
                "skills_required",
                []
            )
        )

        goal_alignment = compute_text_similarity(
            user_goal,
            " ".join(
                [
                    str(job.get("title", "")),
                    str(job.get("domain", "")),
                    str(job.get("description", "")),
                    str(job.get("skills_required", "")),
                ]
            )
        )

        learning_coverage = (
            compute_learning_coverage(
                user_skills,
                job.get(
                    "skills_required",
                    []
                ),
                resources
            )
        )

        confidence = compute_confidence(
            skill_match,
            similarity,
            goal_alignment,
            learning_coverage
        )

        recommendations.append({

            "job":
            job,

            "confidence":
            confidence,

            "skill_match":
            skill_match,

            "similarity":
            round(
                similarity * 100,
                2
            ),

            "goal_alignment":
            round(
                goal_alignment * 100,
                2
            ),

            "learning_coverage":
            learning_coverage
        })

    recommendations.sort(
        key=lambda x: x["confidence"],
        reverse=True
    )

    return recommendations
