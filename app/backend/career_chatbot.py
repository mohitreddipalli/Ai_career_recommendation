def build_context(
    user_skills,
    recommendations,
    top_domains
):

    context = {
        "skills": user_skills,
        "top_domains": top_domains[:5],
        "top_jobs": []
    }

    for rec in recommendations[:10]:

        job = rec.get("job", {})

        context["top_jobs"].append({

            "title": job.get("title", ""),

            "company": job.get("company", ""),

            "location": job.get("location", ""),

            "domain": job.get("domain", ""),

            "skills": job.get(
                "skills_required",
                []
            ),

            "confidence": rec.get(
                "confidence",
                0
            ),

            "skill_match": rec.get(
                "skill_match",
                0
            ),

            "market_demand": rec.get(
                "market_demand",
                0
            ),

            "final_score": rec.get(
                "final_score",
                0
            )
        })

    return context