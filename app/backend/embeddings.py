from sentence_transformers import (
    SentenceTransformer
)
from functools import lru_cache


@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


def build_user_profile_text(
    name,
    skills,
    goal
):

    skills_text = ", ".join(
        skills
    )

    return f"""
Name: {name}

Skills:
{skills_text}

Career Goal:
{goal}
"""


def get_user_embedding(
    profile_text
):

    embedding = get_model().encode(
        profile_text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def get_text_embedding(
    text
):

    embedding = get_model().encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()
