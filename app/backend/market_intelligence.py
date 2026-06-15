from collections import Counter


def compute_market_demand(jobs):

    skill_counter = Counter()

    for job in jobs:

        skills = job.get(
            "skills_required",
            []
        )

        if isinstance(skills, str):
            skills = [
                s.strip()
                for s in skills.split(",")
                if s.strip()
            ]

        for skill in skills:

            skill_counter[
                skill.lower()
            ] += 1

    demand_scores = {}

    total = sum(
        skill_counter.values()
    )

    if total == 0:
        return {}

    for skill, count in skill_counter.items():

        demand_scores[skill] = round(
            (count / total) * 100,
            2
        )

    return demand_scores


def compute_job_market_score(
    job,
    demand_scores
):

    skills = job.get(
        "skills_required",
        []
    )

    if isinstance(skills, str):
        skills = [
            s.strip()
            for s in skills.split(",")
            if s.strip()
        ]

    if not skills:
        return 0

    score = 0

    for skill in skills:

        score += demand_scores.get(
            skill.lower(),
            0
        )

    return round(
        score / len(skills),
        2
    )


def rank_with_market_score(
    recommendations,
    demand_scores
):

    updated = []

    for rec in recommendations:

        market_score = (
            compute_job_market_score(
                rec["job"],
                demand_scores
            )
        )

        final_score = round(

            rec["confidence"] * 0.70 +

            market_score * 0.30

        , 2)

        rec["market_demand"] = round(
            market_score,
            2
        )

        rec["final_score"] = final_score

        updated.append(rec)

    updated.sort(
        key=lambda x: x["final_score"],
        reverse=True
    )

    return updated