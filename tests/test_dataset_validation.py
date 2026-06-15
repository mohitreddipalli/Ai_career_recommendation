from app.backend.data_loader import validate_dataset_requirements


def test_dataset_validation_reports_counts():
    report = validate_dataset_requirements()
    assert set(report["counts"]) == {"internships", "careers", "learning_resources"}
    assert set(report["required"]) == {"internships", "careers", "learning_resources"}
