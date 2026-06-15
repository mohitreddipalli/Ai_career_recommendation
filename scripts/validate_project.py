from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.backend.data_loader import validate_dataset_requirements
SECRET_PATTERNS = [
    "b867" + "ef2a",
    "f8fe1115" + "0a8a98f0c1c3a2de87984481",
    "AI" + "za",
]


def scan_for_known_secrets():
    findings = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in {"venv", "__pycache__", "chroma_db", "chroma_store"} for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern in text:
                findings.append(str(path.relative_to(ROOT)))
    return sorted(set(findings))


def main():
    secrets = scan_for_known_secrets()
    dataset_report = validate_dataset_requirements()

    print("Secret scan:", "PASS" if not secrets else "FAIL")
    for finding in secrets:
        print(f"  exposed pattern in {finding}")

    print("Dataset readiness:")
    for name, count in dataset_report["counts"].items():
        required = dataset_report["required"][name]
        status = "PASS" if dataset_report["passed"][name] else "FAIL"
        print(f"  {name}: {count}/{required} {status}")

    if secrets:
        raise SystemExit(1)

    if not all(dataset_report["passed"].values()):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
