from app.backend.skill_gap import get_matched_skills, get_missing_skills


def test_skill_gap_normalizes_case_and_commas():
    assert get_missing_skills(["Python"], "python, SQL, Docker") == ["docker", "sql"]
    assert get_matched_skills(["Python"], "python, SQL, Docker") == ["python"]
