"""
RAG Document Loader
Loads dataset records and prepares them as documents for ChromaDB ingestion.
Each record is converted to a text representation + metadata.
"""
import pandas as pd

def load_internship_documents(csv_path: str) -> list:
    """
    Load internships CSV and convert each row into a document dict.
    Returns: list of {id, text, metadata}
    """
    # TODO: Implement
    raise NotImplementedError

def load_career_documents(csv_path: str) -> list:
    """Load careers CSV into document format."""
    # TODO: Implement
    raise NotImplementedError

def load_resource_documents(csv_path: str) -> list:
    """Load learning resources CSV into document format."""
    # TODO: Implement
    raise NotImplementedError
