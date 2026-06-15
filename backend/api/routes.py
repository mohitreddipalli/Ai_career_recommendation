from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.backend.data_loader import (
    ensure_catalog_loaded,
    load_learning_resources,
    validate_dataset_requirements,
)
from app.backend.embeddings import build_user_profile_text, get_user_embedding
from app.backend.recommender import rank_recommendations
from app.backend.skill_gap import generate_skill_gap_report
from app.backend.vector_db import search_jobs, store_jobs


router = APIRouter()


class RecommendRequest(BaseModel):
    name: str = ""
    skills: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    career_goal: str = ""
    top_k: int = 5


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/ready")
def ready():
    report = validate_dataset_requirements()
    return {
        "status": "ready" if all(report["passed"].values()) else "degraded",
        "dataset_report": report,
    }


@router.post("/recommend")
def recommend(payload: RecommendRequest):
    jobs = ensure_catalog_loaded()
    store_jobs(jobs)
    profile_text = build_user_profile_text(
        payload.name,
        payload.skills,
        f"{payload.career_goal}. Interests: {', '.join(payload.interests)}",
    )
    embedding = get_user_embedding(profile_text)
    search_results = search_jobs(embedding, n_results=max(payload.top_k, 10))
    resources = load_learning_resources()
    recommendations = rank_recommendations(
        {"skills": payload.skills, "embedding": embedding},
        jobs,
        search_results,
        resources,
    )
    return {
        "recommendations": recommendations[: payload.top_k],
        "dataset_report": validate_dataset_requirements(),
    }


@router.post("/skill-gap")
def skill_gap(payload: RecommendRequest):
    response = recommend(payload)
    jobs = [item["job"] for item in response["recommendations"]]
    return {"skill_gap": generate_skill_gap_report(payload.skills, jobs)}
