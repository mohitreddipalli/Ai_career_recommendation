import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


APP_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings:
    groq_api_key: str
    adzuna_app_id: str
    adzuna_app_key: str
    chroma_persist_dir: str
    datasets_dir: Path
    max_resume_mb: int

    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.adzuna_app_id = os.getenv("ADZUNA_APP_ID", "").strip()
        self.adzuna_app_key = os.getenv("ADZUNA_APP_KEY", "").strip()
        self.chroma_persist_dir = os.getenv(
            "CHROMA_PERSIST_DIR",
            str(PROJECT_ROOT / "chroma_db"),
        )
        self.datasets_dir = Path(
            os.getenv("DATASETS_DIR", str(PROJECT_ROOT / "datasets"))
        )
        self.max_resume_mb = int(os.getenv("MAX_RESUME_MB", "5"))

    @property
    def has_groq(self):
        return bool(self.groq_api_key)

    @property
    def has_adzuna(self):
        return bool(self.adzuna_app_id and self.adzuna_app_key)


@lru_cache(maxsize=1)
def get_settings():
    return Settings()
