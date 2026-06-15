from .config_loader import get_confidence_weights


def calculate_confidence(
    skill_match,
    domain_match,
    goal_alignment,
    resource_score
):
    """Calculate confidence score with dynamic weights from configuration"""
    weights = get_confidence_weights()
    
    skill_match_weight = weights.get("skill_match_weight", 0.40)
    domain_match_weight = weights.get("domain_match_weight", 0.25)
    goal_alignment_weight = weights.get("goal_alignment_weight", 0.20)
    resource_score_weight = weights.get("resource_score_weight", 0.15)

    score = (
        skill_match * skill_match_weight +
        domain_match * domain_match_weight +
        goal_alignment * goal_alignment_weight +
        resource_score * resource_score_weight
    )

    return round(score, 2)