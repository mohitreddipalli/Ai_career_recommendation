from app.backend.recommender import compute_confidence, compute_skill_match


def test_skill_match_is_percentage_of_required_skills():
    assert compute_skill_match(["Python", "SQL"], ["python", "docker"]) == 50.0


def test_confidence_uses_weighted_components():
    score = compute_confidence(
        skill_match=50,
        similarity=0.8,
        goal_alignment=0.7,
        learning_coverage=100,
    )
    assert score == 69.0
