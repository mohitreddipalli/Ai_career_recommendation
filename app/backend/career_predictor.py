from collections import defaultdict


def predict_domains(recommendations):

    domain_scores = defaultdict(list)

    for rec in recommendations:

        job = rec.get("job", {})

        domain = job.get(
            "domain",
            "Other"
        )

        score = rec.get(
            "final_score",
            rec.get(
                "confidence",
                0
            )
        )

        if not domain:
            domain = "Other"

        domain_scores[
            domain
        ].append(score)

    results = []

    for domain, scores in domain_scores.items():

        avg_score = round(
            sum(scores) / len(scores),
            2
        )

        results.append({
            "domain": domain,
            "score": avg_score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:5]