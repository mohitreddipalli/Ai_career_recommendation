def normalize_skills(skills):

    if not skills:
        return set()

    if isinstance(skills, str):

        skills = [
            s.strip().lower()
            for s in skills.split(",")
            if s.strip()
        ]

    elif isinstance(skills, list):

        skills = [
            str(s).strip().lower()
            for s in skills
            if str(s).strip()
        ]

    return set(skills)


def get_missing_skills(
    user_skills,
    required_skills
):

    user_set = normalize_skills(
        user_skills
    )

    required_set = normalize_skills(
        required_skills
    )

    return sorted(
        list(
            required_set - user_set
        )
    )


def get_matched_skills(
    user_skills,
    required_skills
):

    user_set = normalize_skills(
        user_skills
    )

    required_set = normalize_skills(
        required_skills
    )

    return sorted(
        list(
            user_set.intersection(
                required_set
            )
        )
    )


def calculate_readiness_score(
    user_skills,
    required_skills
):

    required_set = normalize_skills(
        required_skills
    )

    if not required_set:
        return 0

    matched = len(
        get_matched_skills(
            user_skills,
            required_skills
        )
    )

    score = (
        matched /
        len(required_set)
    ) * 100

    return round(score, 2)


def generate_skill_gap_report(
    user_skills,
    jobs
):

    report = []

    for job in jobs:

        missing = get_missing_skills(
            user_skills,
            job.get(
                "skills_required",
                []
            )
        )

        readiness = (
            calculate_readiness_score(
                user_skills,
                job.get(
                    "skills_required",
                    []
                )
            )
        )

        report.append({

            "job_id":
            job.get("id"),

            "title":
            job.get("title"),

            "company":
            job.get("company"),

            "missing_skills":
            missing,

            "missing_count":
            len(missing),

            "readiness_score":
            readiness
        })

    return report