"""
Embedding Generator
Converts user profiles and dataset records into dense vectors
using sentence-transformers.

Model: all-MiniLM-L6-v2 (fast, open source, good quality)
"""
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
_model = None

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model

def generate_embedding(text: str) -> list:
    """Generate a single embedding vector for the given text."""
    model = get_model()
    # TODO: Implement
    raise NotImplementedError

def generate_batch_embeddings(texts: list) -> list:
    """Generate embeddings for a list of texts (batch processing)."""
    model = get_model()
    # TODO: Implement
    raise NotImplementedError
